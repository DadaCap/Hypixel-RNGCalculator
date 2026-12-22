//! The Rust version must give the results of the Python one, saved in reference.json by make_reference.py.

use rng_meter::analysis::{Prices, compare, selection_plan};
use rng_meter::data::options::{meters, options};
use rng_meter::meter::{Market, Meter, Setup, Values};
use rng_meter::report::table;
use serde_json::Value;

fn reference() -> Vec<Value> {
    serde_json::from_str(include_str!("reference.json")).unwrap()
}

fn meter(name: &str) -> Meter {
    meters().into_iter().find(|(meter_name, _)| *meter_name == name).unwrap().1
}

fn values(meter: Meter, given: &Value) -> Values {
    let given = given.as_object().unwrap();
    let options = options(meter);
    given
        .iter()
        .map(|(key, value)| (options.iter().find(|option| option.key == key).unwrap().key, value.as_f64().unwrap()))
        .collect()
}

fn setup(case: &Value) -> Setup {
    let meter = meter(case["meter"].as_str().unwrap());
    Setup::new(meter, &values(meter, &case["options"])).unwrap()
}

#[track_caller]
fn assert_close(actual: f64, expected: &Value, what: &str) {
    let expected = expected.as_f64().unwrap();
    assert!((actual - expected).abs() <= 1e-9 * expected.abs(), "{what}: {actual} instead of {expected}");
}

/// Same text, apart from the last digit of a number, which depends on the order of the additions.
#[track_caller]
fn assert_same_table(actual: &str, expected: &str, what: &str) {
    let number = |cell: &str| cell.trim().replace(',', "").parse::<f64>().ok();
    assert_eq!(actual.lines().count(), expected.lines().count(), "{what}");
    for (line, expected_line) in actual.lines().zip(expected.lines()) {
        assert_eq!(line.len(), expected_line.len(), "{what}");
        for (cell, expected_cell) in line.split('|').zip(expected_line.split('|')) {
            let same_number = number(cell).zip(number(expected_cell)).is_some_and(|(a, b)| (a - b).abs() < 0.011);
            assert!(cell == expected_cell || same_number, "{what}: {line} instead of {expected_line}");
        }
    }
}

#[test]
fn every_meter_gives_the_results_of_the_python_version() {
    let cases = reference();
    let covered = |(name, _): &(&str, Meter)| cases.iter().any(|case| case["meter"] == *name);
    assert!(meters().iter().all(covered));

    for case in &cases {
        let what = format!("{} {}", case["meter"], case["options"]);
        let setup = setup(case);
        assert_close(setup.exp_per_action(), &case["exp_per_action"], &what);
        assert_eq!(setup.final_magic_find(), case["final_magic_find"].as_f64(), "{what}");

        let drops = setup.drops();
        let expected_drops = case["drops"].as_array().unwrap();
        assert_eq!(drops.len(), expected_drops.len(), "{what}");
        let mut prices = Prices::new();
        for (drop, expected) in drops.iter().zip(expected_drops) {
            let what = format!("{what} {}", drop.name);
            let market = match drop.market {
                Market::Bazaar => "bazaar",
                Market::Auction => "auction",
                Market::SkyHelper => "skyhelper",
                Market::Untradeable => "untradeable",
            };
            assert_eq!([drop.id, drop.name, market], [&expected["id"], &expected["name"], &expected["market"]]);
            assert_close(drop.required_exp, &expected["required_exp"], &what);
            assert_close(drop.amount, &expected["amount"], &what);
            assert_close(drop.cost, &expected["cost"], &what);
            for (multiplier, chance) in
                [1.0, 1.3, 2.0, 2.6, 3.0].into_iter().zip(expected["chances"].as_array().unwrap())
            {
                assert_close(drop.chance.at(multiplier), chance, &what);
            }
            prices.insert(drop.id, expected["price"].as_f64().unwrap());
        }

        assert_same_table(&table(setup.meter, &compare(&setup, &prices)), case["table"].as_str().unwrap(), &what);

        let plan = selection_plan(&setup, &prices, case["plan_budget"].as_f64().unwrap());
        let expected_plan = case["plan"].as_array().unwrap();
        assert_eq!(plan.len(), expected_plan.len(), "{what}");
        for (step, expected) in plan.iter().zip(expected_plan) {
            assert_eq!(step.name, expected[0], "{what}");
            assert_close(step.start_exp, &expected[1], &what);
            assert_close(step.end_exp, &expected[2], &what);
            assert_eq!(step.guaranteed, expected[3], "{what}");
        }
    }
}

#[test]
fn invalid_setups_are_rejected() {
    let cases: [(&str, Values, &str); 10] = [
        ("wolf", [].into(), "tier is required"),
        ("enderman", [("tier", 5.0)].into(), "tier must be one of 3, 4"),
        ("wolf", [("tier", 5.0), ("highest_tier", 4.0)].into(), "at least the boss tier"),
        ("wolf", [("tier", 4.0), ("arcane_fortune", 1.0)].into(), "must be 0 below tier 5"),
        ("wolf", [("tier", 4.0), ("shriveled_bracelet", 1.0)].into(), "not an option of this meter"),
        ("wolf", [("tier", 5.0), ("base_magic_find", f64::NAN)].into(), "between 0 and 500"),
        ("vampire", [("tier", 5.0), ("slayer_level", 6.0)].into(), "between 0 and 5"),
        ("f6", [("score", 299.0)].into(), "at least 300"),
        ("f1", [("boss_luck", 2.0)].into(), "one of 0, 1, 3, 5, 10"),
        ("experimentation", [("enchanting_exp", 1000.0)].into(), "between 400000 and"),
    ];
    for (name, values, message) in cases {
        let error = Setup::new(meter(name), &values).unwrap_err();
        assert!(error.contains(message), "{name}: {error}");
    }
}

#[test]
fn typed_values_are_read_back() {
    for (name, meter) in meters() {
        for option in options(meter) {
            let allowed = (0..=40_000).map(f64::from).filter(|value| option.accepts(*value));
            for value in allowed {
                assert_eq!(option.parse(&option.text(value)), Ok(value), "{name} {}", option.key);
            }
            assert!(option.parse("").is_err() && option.parse("-1").is_err(), "{name} {}", option.key);
        }
    }
}
