//! The table that compares the items of a meter.

use std::cmp::Ordering;

use gpui_kit::component::ActiveTheme as _;
use gpui_kit::component::table::{Column, ColumnSort, TableDelegate, TableState};
use gpui_kit::prelude::FluentBuilder as _;
use gpui_kit::*;
use rng_meter::analysis::{MeterUse, Row, best};
use rng_meter::report::number;

#[derive(Clone, Copy, PartialEq)]
enum Field {
    Name,
    MeterUse,
    Gain,
    CoinsPerAction,
    CoinsPerExp,
    Value,
    ActionsPerDrop,
}

const FIELDS: [(Field, f32); 7] = [
    (Field::Name, 218.),
    (Field::MeterUse, 220.),
    (Field::Gain, 95.),
    (Field::CoinsPerAction, 105.),
    (Field::CoinsPerExp, 90.),
    (Field::Value, 100.),
    (Field::ActionsPerDrop, 85.),
];

impl Field {
    fn title(self, action: &str) -> String {
        match self {
            Self::Name => "Item".into(),
            Self::MeterUse => "Select it".into(),
            Self::Gain => format!("Gain / {action}"),
            Self::CoinsPerAction => format!("Coins / {action}"),
            Self::CoinsPerExp => "Coins / EXP".into(),
            Self::Value => "Drop value".into(),
            Self::ActionsPerDrop => format!("Avg. {}", plural(action)),
        }
    }

    fn text(self, row: &Row) -> String {
        match self {
            Self::Name => row.name.into(),
            Self::MeterUse => match row.meter_use {
                MeterUse::UpTo(exp) => format!("Until {} XP, then at full", number(exp, 0)),
                MeterUse::WhenFull => "Only at full".into(),
                MeterUse::Always => "Always".into(),
            },
            Self::Gain => number(row.gain, 0),
            Self::CoinsPerAction => number(row.coins_per_action, 0),
            Self::CoinsPerExp => number(row.coins_per_exp, 2),
            Self::Value => number(row.value, 0),
            Self::ActionsPerDrop => number(row.actions_per_drop, 1),
        }
    }

    fn compare(self, a: &Row, b: &Row) -> Ordering {
        match self {
            Self::Name => a.name.cmp(b.name),
            Self::MeterUse => a.meter_use.to_string().cmp(&b.meter_use.to_string()),
            Self::Gain => a.gain.total_cmp(&b.gain),
            Self::CoinsPerAction => a.coins_per_action.total_cmp(&b.coins_per_action),
            Self::CoinsPerExp => a.coins_per_exp.total_cmp(&b.coins_per_exp),
            Self::Value => a.value.total_cmp(&b.value),
            Self::ActionsPerDrop => a.actions_per_drop.total_cmp(&b.actions_per_drop),
        }
    }

    fn is_text(self) -> bool {
        matches!(self, Self::Name | Self::MeterUse)
    }
}

pub fn plural(action: &str) -> &'static str {
    match action {
        "boss" => "bosses",
        "run" => "runs",
        "bundle" => "bundles",
        "corpse" => "corpses",
        _ => "games",
    }
}

pub struct Results {
    action: &'static str,
    /// In the order of the meter.
    rows: Vec<Row>,
    /// Positions in `rows`, in the order of the table.
    order: Vec<usize>,
    best: Option<&'static str>,
    sort: (Field, ColumnSort),
}

impl Results {
    pub fn new() -> Self {
        Self {
            action: "boss",
            rows: Vec::new(),
            order: Vec::new(),
            best: None,
            sort: (Field::Gain, ColumnSort::Descending),
        }
    }

    pub fn set_rows(&mut self, action: &'static str, rows: Vec<Row>) {
        self.action = action;
        // Nothing is the best when nothing is worth anything.
        self.best = best(&rows).filter(|row| row.gain > 0.0).map(|row| row.name);
        self.rows = rows;
        self.sort_rows();
    }

    pub fn best(&self) -> Option<&Row> {
        self.rows.iter().find(|row| Some(row.name) == self.best)
    }

    pub fn is_empty(&self) -> bool {
        self.rows.is_empty()
    }

    fn sort_rows(&mut self) {
        let (field, sort) = self.sort;
        self.order = (0..self.rows.len()).collect();
        let compare = |a: &usize, b: &usize| field.compare(&self.rows[*a], &self.rows[*b]);
        match sort {
            ColumnSort::Ascending => self.order.sort_by(compare),
            ColumnSort::Descending => self.order.sort_by(|a, b| compare(b, a)),
            ColumnSort::Default => {}
        }
    }
}

impl TableDelegate for Results {
    fn columns_count(&self, _: &App) -> usize {
        FIELDS.len()
    }

    fn rows_count(&self, _: &App) -> usize {
        self.order.len()
    }

    fn column(&self, col_ix: usize, _: &App) -> Column {
        let (field, width) = FIELDS[col_ix];
        let sort = if field == self.sort.0 { self.sort.1 } else { ColumnSort::Default };
        let title = field.title(self.action);
        let column = Column::new(title.clone(), title).width(width).sort(sort).movable(false);
        if field.is_text() { column } else { column.text_right() }
    }

    fn perform_sort(&mut self, col_ix: usize, sort: ColumnSort, _: &mut Window, _: &mut Context<TableState<Self>>) {
        self.sort = (FIELDS[col_ix].0, sort);
        self.sort_rows();
    }

    fn render_td(
        &mut self,
        row_ix: usize,
        col_ix: usize,
        _: &mut Window,
        cx: &mut Context<TableState<Self>>,
    ) -> impl IntoElement {
        let row = &self.rows[self.order[row_ix]];
        let field = FIELDS[col_ix].0;
        let is_best = Some(row.name) == self.best;
        div()
            .truncate()
            .when(is_best, |cell| cell.font_weight(FontWeight::SEMIBOLD))
            .when(is_best && matches!(field, Field::Name | Field::Gain), |cell| cell.text_color(cx.theme().success))
            .when(row.value <= 0.0, |cell| cell.text_color(cx.theme().muted_foreground))
            .child(field.text(row))
    }

    fn cell_label(&self, row_ix: usize, col_ix: usize, _: &App) -> Option<SharedString> {
        Some(FIELDS[col_ix].0.text(&self.rows[self.order[row_ix]]).into())
    }

    fn render_empty(&mut self, _: &mut Window, _: &mut Context<TableState<Self>>) -> impl IntoElement {
        div()
    }
}

#[cfg(test)]
mod tests {
    // Not `super::*`: GPUI has its own `test` attribute.
    use gpui_kit::component::table::ColumnSort;
    use rng_meter::analysis::{MeterUse, Row};

    use super::{Field, Results};

    fn row(name: &'static str, gain: f64, value: f64) -> Row {
        Row {
            name,
            required_exp: 1.0,
            value,
            actions_per_drop: 1.0,
            coins_per_exp: 1.0,
            coins_per_action: 1.0,
            gain,
            meter_use: MeterUse::Always,
        }
    }

    fn names(results: &Results) -> Vec<&str> {
        results.order.iter().map(|index| results.rows[*index].name).collect()
    }

    #[test]
    fn the_table_is_sorted_and_the_best_item_does_not_depend_on_it() {
        let mut results = Results::new();
        results.set_rows("run", vec![row("a", 1.0, 9.0), row("b", 3.0, 1.0), row("c", 2.0, 5.0)]);
        assert_eq!(names(&results), ["b", "c", "a"]);
        results.sort = (Field::Value, ColumnSort::Ascending);
        results.sort_rows();
        assert_eq!(names(&results), ["b", "c", "a"]);
        results.sort = (Field::Value, ColumnSort::Default);
        results.sort_rows();
        assert_eq!(names(&results), ["a", "b", "c"]);
        assert_eq!(results.best().unwrap().name, "b");
    }

    #[test]
    fn nothing_is_best_without_prices() {
        let mut results = Results::new();
        results.set_rows("run", vec![row("a", 0.0, 0.0)]);
        assert!(results.best().is_none() && !results.is_empty());
    }
}
