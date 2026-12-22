//! Command line of the calculator: takes the setup from the arguments, or asks for it when there are none.

use std::io::{self, Write};
use std::process::ExitCode;

use clap::{Arg, ArgAction, ArgMatches, Command};
use rng_meter::analysis::compare;
use rng_meter::data::options::{Default, Opt, meters, options};
use rng_meter::market::PriceClient;
use rng_meter::meter::{Meter, Setup, Values};
use rng_meter::report::table;

fn argument(option: Opt) -> Arg {
    let arg = Arg::new(option.key).long(option.key.replace('_', "-"));
    if option.is_toggle() {
        return arg.help(option.label).action(ArgAction::SetTrue);
    }
    let default = match option.default {
        Default::Required => "required".into(),
        Default::Value(value) => format!("default: {value}"),
        Default::SameAs(key) => format!("default: --{key}"),
    };
    arg.help(format!("{} ({}, {default})", option.label, option.allowed()))
        .required(matches!(option.default, Default::Required))
        .value_name("VALUE")
        .value_parser(move |text: &str| option.parse(text))
}

fn command() -> Command {
    Command::new("rng-meter")
        .about("Compare what to select on your RNG meter. Run without arguments to be asked for each value.")
        .disable_help_subcommand(true)
        .subcommands(meters().into_iter().map(|(name, meter)| {
            Command::new(name)
                .about(format!("Coins per {} for each item", meter.action()))
                .args(options(meter).into_iter().map(argument))
        }))
}

fn given_values(meter: Meter, matches: &ArgMatches) -> Values {
    let value = |option: &Opt| {
        if option.is_toggle() {
            return Some(f64::from(matches.get_flag(option.key)));
        }
        matches.get_one(option.key).copied()
    };
    options(meter).iter().filter_map(|option| Some((option.key, value(option)?))).collect()
}

/// Asks until the answer is valid. Fails when the input ends.
fn ask<T>(question: &str, read: impl Fn(&str) -> Result<T, String>) -> io::Result<T> {
    loop {
        print!("{question}: ");
        io::stdout().flush()?;
        let mut answer = String::new();
        if io::stdin().read_line(&mut answer)? == 0 {
            return Err(io::ErrorKind::UnexpectedEof.into());
        }
        match read(answer.trim()) {
            Ok(value) => return Ok(value),
            Err(error) => println!("  Invalid answer: {error}"),
        }
    }
}

fn ask_setup() -> io::Result<Setup> {
    let meters = meters();
    let names: Vec<&str> = meters.iter().map(|(name, _)| *name).collect();
    let meter = ask(&format!("Meter ({})", names.join(", ")), |answer| {
        let found = meters.iter().find(|(name, _)| name.eq_ignore_ascii_case(answer));
        found.map(|(_, meter)| *meter).ok_or_else(|| "pick one of the listed meters".into())
    })?;

    let mut values = Values::new();
    let options = options(meter);
    for option in &options {
        if values.get("tier").is_some_and(|tier| *tier < f64::from(option.min_tier)) {
            continue;
        }
        let default = match option.default {
            Default::Required => None,
            Default::Value(value) => Some(value),
            Default::SameAs(key) => values.get(key).copied(),
        };
        let question = match default {
            _ if option.is_toggle() => format!("{} (y/n) [n]", option.label),
            Some(default) => format!("{} ({}) [{}]", option.label, option.allowed(), option.text(default)),
            None => format!("{} ({})", option.label, option.allowed()),
        };
        let value = ask(&question, |answer| {
            let value = match default {
                Some(default) if answer.is_empty() => default,
                _ => option.parse(answer)?,
            };
            let mut values = values.clone();
            values.insert(option.key, value);
            // Options that are still to come are required: only check the ones answered so far.
            let missing_required =
                options.iter().any(|o| matches!(o.default, Default::Required) && !values.contains_key(o.key));
            if !missing_required {
                Setup::new(meter, &values)?;
            }
            Ok(value)
        })?;
        values.insert(option.key, value);
    }
    Setup::new(meter, &values).map_err(io::Error::other)
}

fn main() -> ExitCode {
    let setup = if std::env::args_os().len() > 1 {
        let mut command = command().subcommand_required(true);
        let matches = command.get_matches_mut();
        let (name, matches) = matches.subcommand().expect("clap requires a meter");
        let (_, meter) =
            meters().into_iter().find(|(meter_name, _)| *meter_name == name).expect("clap checks the meter");
        Setup::new(meter, &given_values(meter, matches))
            .unwrap_or_else(|error| command.error(clap::error::ErrorKind::ValueValidation, error).exit())
    } else {
        match ask_setup() {
            Ok(setup) => setup,
            Err(_) => {
                eprintln!("\nCancelled.");
                return ExitCode::FAILURE;
            }
        }
    };

    let quote = PriceClient::default().quote(&setup.drops());
    for warning in &quote.warnings {
        eprintln!("Warning: {warning}");
    }
    if let Some(magic_find) = setup.final_magic_find() {
        println!("Final Magic Find: {magic_find}");
    }
    println!("{}", table(setup.meter, &compare(&setup, &quote.prices)));
    ExitCode::SUCCESS
}
