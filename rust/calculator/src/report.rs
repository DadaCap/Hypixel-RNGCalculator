//! Text output of the calculator.

use std::fmt;

use crate::analysis::{MeterUse, Row, best};
use crate::meter::Meter;

/// A number with thousands separators, such as 1,234.50.
pub fn number(value: f64, decimals: usize) -> String {
    let text = format!("{value:.decimals$}");
    let (sign, digits) = text.split_at(usize::from(text.starts_with('-')));
    let whole_length = digits.find('.').unwrap_or(digits.len());
    let mut result = sign.to_string();
    for (index, digit) in digits.chars().enumerate() {
        if index > 0 && index < whole_length && (whole_length - index).is_multiple_of(3) {
            result.push(',');
        }
        result.push(digit);
    }
    result
}

impl fmt::Display for MeterUse {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Always => formatter.write_str("Always"),
            Self::UpTo(exp) => write!(formatter, "Up to {} Exp, then when full", number(*exp, 0)),
            Self::WhenFull => formatter.write_str("When full"),
        }
    }
}

/// Table of coins per EXP (CPE), coins per action, gain, and the best meter use.
///
/// The second header is CP plus the first letter of the action, such as CPB for a boss or CPR for a run.
pub fn table(meter: Meter, rows: &[Row]) -> String {
    let action = meter.action()[..1].to_uppercase();
    let mut lines = vec![["Item".into(), "CPE".into(), format!("CP{action}"), "Gain".into(), "Meter".into()]];
    lines.extend(rows.iter().map(|row| {
        [
            row.name.into(),
            number(row.coins_per_exp, 2),
            number(row.coins_per_action, 2),
            number(row.gain, 2),
            row.meter_use.to_string(),
        ]
    }));
    if let Some(best) = best(rows) {
        lines.push(["BEST".into(), String::new(), String::new(), String::new(), format!(": {}", best.name)]);
    }
    grid(&lines)
}

/// The first line is the header; the first and last columns are aligned left, the others right.
fn grid(lines: &[[String; 5]]) -> String {
    let widths: [usize; 5] =
        std::array::from_fn(|column| lines.iter().map(|line| line[column].chars().count()).max().unwrap_or(0));
    let rule = |fill: &str| widths.map(|width| format!("+{}", fill.repeat(width + 2))).concat() + "+";
    let mut output = vec![rule("-")];
    for (index, line) in lines.iter().enumerate() {
        let cells: [String; 5] = std::array::from_fn(|column| {
            let (cell, width) = (&line[column], widths[column]);
            if matches!(column, 0 | 4) { format!("| {cell:<width$} ") } else { format!("| {cell:>width$} ") }
        });
        output.push(cells.concat() + "|");
        output.push(rule(if index == 0 { "=" } else { "-" }));
    }
    output.join("\n")
}
