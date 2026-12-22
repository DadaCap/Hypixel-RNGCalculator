//! Cached prices from the bazaar, recent auctions and SkyHelper.

use std::collections::HashMap;
use std::error::Error;
use std::sync::{Mutex, PoisonError};
use std::thread;
use std::time::{Duration, Instant};

use jiff::{SignedDuration, Timestamp, civil::DateTime, tz::TimeZone};
use serde_json::Value;
use ureq::Agent;
use ureq::tls::{RootCerts, TlsConfig, TlsProvider};

use crate::analysis::Prices;
use crate::meter::{Drop, Market};

const SKYHELPER_PRICES_URL: &str = "https://raw.githubusercontent.com/SkyHelperBot/Prices/main/pricesV2.json";
const HYPIXEL_BAZAAR_URL: &str = "https://api.hypixel.net/v2/skyblock/bazaar";
const COFLNET_AUCTIONS_URL: &str = "https://sky.coflnet.com/api/auctions/tag";

const SKYHELPER_CACHE_TTL: Duration = Duration::from_secs(5 * 60);
const BAZAAR_CACHE_TTL: Duration = Duration::from_secs(60);
const AUCTION_CACHE_TTL: Duration = Duration::from_secs(5 * 60);
const SALES_WINDOW: SignedDuration = SignedDuration::from_hours(7 * 24);

const REQUEST_TIMEOUT: Duration = Duration::from_secs(15);
const SKYHELPER_ATTEMPTS: usize = 3;
/// Enough to be quick without flooding Coflnet.
const AUCTION_THREADS: usize = 4;
const MAX_RESPONSE_BYTES: u64 = 64 * 1024 * 1024;

type PriceTable = HashMap<String, f64>;
type FetchResult<T> = Result<T, Box<dyn Error + Send + Sync>>;

/// Last successful price table of one source.
#[derive(Default)]
struct Cache(Mutex<Option<(Instant, PriceTable)>>);

impl Cache {
    /// The cached prices while they are fresh, else new ones, else the last known ones with a warning.
    fn get(
        &self,
        source: &str,
        ttl: Duration,
        fetch: impl FnOnce() -> FetchResult<PriceTable>,
    ) -> (PriceTable, Option<String>) {
        let mut cached = self.0.lock().unwrap_or_else(PoisonError::into_inner);
        if let Some((fetched_at, prices)) = &*cached
            && fetched_at.elapsed() < ttl
        {
            return (prices.clone(), None);
        }
        match fetch() {
            Ok(prices) => {
                *cached = Some((Instant::now(), prices.clone()));
                (prices, None)
            }
            Err(error) => match &*cached {
                Some((_, prices)) => {
                    (prices.clone(), Some(format!("{source} is unreachable, using older prices: {error}")))
                }
                None => (PriceTable::new(), Some(format!("{source} is unreachable: {error}"))),
            },
        }
    }
}

/// Prices of a set of drops, and what went wrong while fetching them.
pub struct Quote {
    pub prices: Prices,
    pub warnings: Vec<String>,
}

pub struct PriceClient {
    agent: Agent,
    skyhelper: Cache,
    bazaar: Cache,
    auctions: Mutex<HashMap<&'static str, (Instant, f64)>>,
}

pub(crate) fn agent() -> Agent {
    let tls = TlsConfig::builder().provider(TlsProvider::NativeTls).root_certs(RootCerts::PlatformVerifier).build();
    Agent::config_builder()
        .timeout_global(Some(REQUEST_TIMEOUT))
        .user_agent("rng-meter/0.1")
        .tls_config(tls)
        .build()
        .into()
}

impl std::default::Default for PriceClient {
    fn default() -> Self {
        Self { agent: agent(), skyhelper: Cache::default(), bazaar: Cache::default(), auctions: Mutex::default() }
    }
}

impl PriceClient {
    /// Finds each drop's unit price on its market, then on SkyHelper.
    pub fn quote(&self, drops: &[Drop]) -> Quote {
        let ((bazaar, bazaar_warning), (skyhelper, skyhelper_warning), (auctions, failed_auctions)) =
            thread::scope(|scope| {
                let bazaar = scope.spawn(|| self.bazaar.get("The Bazaar", BAZAAR_CACHE_TTL, || self.fetch_bazaar()));
                let skyhelper =
                    scope.spawn(|| self.skyhelper.get("SkyHelper", SKYHELPER_CACHE_TTL, || self.fetch_skyhelper()));
                let auctions = self.auction_prices(drops);
                (bazaar.join().expect("bazaar thread"), skyhelper.join().expect("SkyHelper thread"), auctions)
            });

        let mut warnings: Vec<String> = [bazaar_warning, skyhelper_warning].into_iter().flatten().collect();
        if failed_auctions > 0 {
            warnings.push(format!("Coflnet did not answer for {failed_auctions} items, using SkyHelper for them"));
        }
        let prices = drops
            .iter()
            .filter(|drop| drop.market != Market::Untradeable)
            .filter_map(|drop| {
                let market_id = drop.id.replace(';', "_");
                let own_market = match drop.market {
                    Market::Bazaar => bazaar.get(&market_id).copied().filter(|price| *price > 0.0),
                    Market::Auction => auctions.get(drop.id).copied(),
                    Market::SkyHelper | Market::Untradeable => None,
                };
                Some((drop.id, own_market.or_else(|| skyhelper.get(&market_id).copied())?))
            })
            .collect();
        Quote { prices, warnings }
    }

    /// Forgets cached prices, so that the next quote is up to date.
    pub fn refresh(&self) {
        // Keeps the tables as a fallback: only their age is reset.
        for cache in [&self.skyhelper, &self.bazaar] {
            if let Some((fetched_at, _)) = &mut *cache.0.lock().unwrap_or_else(PoisonError::into_inner) {
                *fetched_at = fetched_at.checked_sub(SKYHELPER_CACHE_TTL).unwrap_or(*fetched_at);
            }
        }
        self.auctions.lock().unwrap_or_else(PoisonError::into_inner).clear();
    }

    fn get_json(&self, url: &str) -> FetchResult<Value> {
        Ok(self.agent.get(url).call()?.body_mut().with_config().limit(MAX_RESPONSE_BYTES).read_json()?)
    }

    fn fetch_skyhelper(&self) -> FetchResult<PriceTable> {
        let mut result = Err("no attempt".into());
        for _ in 0..SKYHELPER_ATTEMPTS {
            result = self.get_json(SKYHELPER_PRICES_URL).and_then(|json| parse_skyhelper(&json));
            if result.is_ok() {
                break;
            }
        }
        result
    }

    fn fetch_bazaar(&self) -> FetchResult<PriceTable> {
        parse_bazaar(&self.get_json(HYPIXEL_BAZAAR_URL)?)
    }

    /// Prices of the auctioned drops, and how many could not be asked for.
    fn auction_prices(&self, drops: &[Drop]) -> (HashMap<&'static str, f64>, usize) {
        let ids: Vec<&'static str> =
            drops.iter().filter(|drop| drop.market == Market::Auction).map(|drop| drop.id).collect();
        let results: Vec<(&'static str, FetchResult<Option<f64>>)> = thread::scope(|scope| {
            let workers: Vec<_> = (0..AUCTION_THREADS)
                .map(|first| {
                    let ids = ids.iter().skip(first).step_by(AUCTION_THREADS);
                    scope.spawn(move || ids.map(|id| (*id, self.auction_price(id))).collect::<Vec<_>>())
                })
                .collect();
            workers.into_iter().flat_map(|worker| worker.join().expect("auction thread")).collect()
        });
        let failed = results.iter().filter(|(_, result)| result.is_err()).count();
        let prices = results.into_iter().filter_map(|(id, result)| Some((id, result.ok()??))).collect();
        (prices, failed)
    }

    /// The mean recent BIN sale price, else the lowest active BIN, else None.
    fn auction_price(&self, id: &'static str) -> FetchResult<Option<f64>> {
        let auctions = || self.auctions.lock().unwrap_or_else(PoisonError::into_inner);
        if let Some((fetched_at, price)) = auctions().get(id)
            && fetched_at.elapsed() < AUCTION_CACHE_TTL
        {
            return Ok(Some(*price));
        }
        let tag = id.split(';').next().unwrap_or(id);
        let cutoff = Timestamp::now() - SALES_WINDOW;
        let sold = self.get_json(&format!("{COFLNET_AUCTIONS_URL}/{tag}/sold?pageSize=1000"));
        let price = match sold.map(|sold| mean_sale_price(&sold, cutoff)) {
            Ok(Some(price)) => Some(price),
            _ => lowest_bin(&self.get_json(&format!("{COFLNET_AUCTIONS_URL}/{tag}/active/bin"))?),
        };
        if let Some(price) = price {
            auctions().insert(id, (Instant::now(), price));
        }
        Ok(price)
    }
}

fn parse_skyhelper(json: &Value) -> FetchResult<PriceTable> {
    let prices = json.as_object().ok_or("unexpected answer")?;
    Ok(prices.iter().filter_map(|(id, price)| Some((id.clone(), price.as_f64()?))).collect())
}

/// Instant-sell prices.
fn parse_bazaar(json: &Value) -> FetchResult<PriceTable> {
    let products = json["products"].as_object().ok_or("unexpected answer")?;
    Ok(products
        .iter()
        .filter_map(|(id, product)| Some((id.clone(), product["quick_status"]["sellPrice"].as_f64()?)))
        .collect())
}

fn is_bin(auction: &Value) -> bool {
    auction["bin"].as_bool().unwrap_or(false)
}

fn unit_price(auction: &Value, total: &str) -> Option<f64> {
    let total = auction[total].as_f64().filter(|total| *total > 0.0)?;
    Some(total / auction["count"].as_f64().unwrap_or(1.0).max(1.0))
}

fn mean_sale_price(auctions: &Value, cutoff: Timestamp) -> Option<f64> {
    let prices: Vec<f64> = auctions
        .as_array()?
        .iter()
        .filter(|auction| is_bin(auction) && !ended_before(auction["end"].as_str(), cutoff))
        .filter_map(|auction| unit_price(auction, "highestBidAmount").or_else(|| unit_price(auction, "startingBid")))
        .collect();
    (!prices.is_empty()).then(|| prices.iter().sum::<f64>() / prices.len() as f64)
}

/// Auctions with a missing or unreadable end date count as recent; a date without an offset is in UTC.
fn ended_before(end: Option<&str>, cutoff: Timestamp) -> bool {
    let Some(end) = end else { return false };
    let ended_at = end
        .parse::<Timestamp>()
        .or_else(|_| end.parse::<DateTime>()?.to_zoned(TimeZone::UTC).map(|zoned| zoned.timestamp()));
    ended_at.is_ok_and(|ended_at| ended_at < cutoff)
}

fn lowest_bin(auctions: &Value) -> Option<f64> {
    let bins = auctions.as_array()?.iter().filter(|auction| is_bin(auction));
    bins.filter_map(|auction| unit_price(auction, "startingBid")).reduce(f64::min)
}

#[cfg(test)]
mod tests {
    use serde_json::json;

    use super::*;

    #[test]
    fn mean_sale_price_counts_recent_bins_per_unit() {
        let cutoff = "2026-12-10T00:00:00Z".parse().unwrap();
        let sold = json!([
            {"bin": true, "end": "2026-12-12T00:00:00", "highestBidAmount": 100, "count": 2},
            {"bin": true, "end": "2026-12-12T00:00:00Z", "highestBidAmount": 0, "startingBid": 150},
            {"bin": true, "end": "someday", "highestBidAmount": 100},
            {"bin": true, "end": "2026-12-09T23:59:59", "highestBidAmount": 9_999},
            {"bin": false, "end": "2026-12-12T00:00:00", "highestBidAmount": 9_999},
        ]);
        assert_eq!(mean_sale_price(&sold, cutoff), Some(100.0));
        assert_eq!(mean_sale_price(&json!([]), cutoff), None);
    }

    #[test]
    fn lowest_bin_is_per_unit() {
        let active = json!([
            {"bin": true, "startingBid": 90, "count": 3},
            {"bin": true, "startingBid": 40},
            {"bin": false, "startingBid": 1},
        ]);
        assert_eq!(lowest_bin(&active), Some(30.0));
    }

    #[test]
    fn bazaar_uses_the_instant_sell_price() {
        let answer = json!({"products": {"A": {"quick_status": {"sellPrice": 5.5, "buyPrice": 9}}, "B": {}}});
        assert_eq!(parse_bazaar(&answer).unwrap(), PriceTable::from([("A".into(), 5.5)]));
        assert!(parse_bazaar(&json!({"success": false})).is_err());
    }

    #[test]
    fn older_prices_are_kept_when_the_source_is_down() {
        let cache = Cache::default();
        let table = PriceTable::from([("A".into(), 1.0)]);
        assert_eq!(cache.get("X", Duration::ZERO, || Ok(table.clone())), (table.clone(), None));
        let (prices, warning) = cache.get("X", Duration::ZERO, || Err("down".into()));
        assert_eq!(prices, table);
        assert!(warning.unwrap().contains("older prices"));
        assert_eq!(cache.get("X", Duration::from_secs(60), || unreachable!()).0, table);
    }
}
