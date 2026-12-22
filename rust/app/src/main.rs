//! Window of the calculator: pick a meter, set it up, and see what to select.

#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod appearance;
mod results;
mod settings;
mod settings_page;
mod store;

use std::collections::HashMap;
use std::path::PathBuf;
use std::sync::Arc;
use std::time::Duration;

use gpui_kit::component::alert::Alert;
use gpui_kit::component::button::{Button, ButtonGroup, ButtonVariants as _};
use gpui_kit::component::input::{InputEvent, InputState, NumberInput};
use gpui_kit::component::scroll::ScrollableElement as _;
use gpui_kit::component::switch::Switch;
use gpui_kit::component::table::{DataTable, TableState};
use gpui_kit::component::{
    ActiveTheme as _, Disableable as _, IconName, Selectable as _, Sizable as _, TitleBar, h_flex, v_flex,
};
use gpui_kit::prelude::FluentBuilder as _;
use gpui_kit::*;
use rng_meter::analysis::{MeterUse, Row, compare};
use rng_meter::data::options::{self, Choice, Opt, meters, options};
use rng_meter::market::PriceClient;
use rng_meter::meter::Meter;
use rng_meter::report::number;

use results::{Results, plural};
use settings::{Id, Settings, id, manual_options, segments};
use settings_page::Account;
use store::Saved;

/// Waits for the player to finish typing.
const CALCULATION_DELAY: Duration = Duration::from_millis(250);

struct Field {
    meter: Meter,
    option: Opt,
    state: Entity<InputState>,
    _changes: Subscription,
}

struct Calculator {
    meter: Meter,
    /// Whether the settings page is open instead of the meter.
    in_settings: bool,
    settings: Settings,
    /// Everything that is kept, except that the answers are taken from `settings`.
    saved: Saved,
    file: Option<PathBuf>,
    /// What went wrong with the settings file.
    file_error: Option<String>,
    account: Account,
    /// Whether the mayor has the Pathfinder perk, when known.
    pathfinder: Option<bool>,
    inputs: HashMap<Id, Field>,
    table: Entity<TableState<Results>>,
    prices: Arc<PriceClient>,
    /// What the player has to do before there is something to calculate.
    message: Option<String>,
    warnings: Vec<String>,
    magic_find: Option<f64>,
    /// The running calculation; replacing it drops the previous one.
    calculation: Option<Task<()>>,
}

fn capitalized(text: &str) -> String {
    let mut letters = text.chars();
    letters.next().map_or_else(String::new, |first| first.to_uppercase().chain(letters).collect())
}

fn meter_title(name: &str, meter: Meter) -> String {
    match meter {
        Meter::Slayer(_) => format!("{} Slayer", capitalized(name)),
        Meter::Catacombs(_) if name.starts_with('f') => format!("Catacombs Floor {}", &name[1..]),
        Meter::Catacombs(_) => format!("Master Mode Floor {}", &name[1..]),
        Meter::Nucleus => "Crystal Nucleus".into(),
        Meter::Corpses => "Frozen Corpses".into(),
        Meter::Experimentation => "Experimentation Table".into(),
    }
}

impl Calculator {
    fn new(window: &mut Window, cx: &mut Context<Self>) -> Self {
        let table =
            cx.new(|cx| TableState::new(Results::new(), window, cx).col_selectable(false).row_selectable(false));
        let file = store::path();
        let (saved, file_error) = file.as_deref().map_or_else(Default::default, store::load);
        saved.appearance.apply(cx);
        let mut calculator = Self {
            meter: meters()[0].1,
            in_settings: false,
            settings: Settings::new(saved.answers.clone()),
            account: Account::new(&saved.username, window, cx),
            saved,
            file,
            file_error,
            pathfinder: None,
            inputs: HashMap::new(),
            table,
            prices: Arc::default(),
            message: None,
            warnings: Vec::new(),
            magic_find: None,
            calculation: None,
        };
        calculator.use_profile(window, cx);
        calculator.open_meter(calculator.meter, window, cx);
        calculator.load_account(window, cx);
        calculator
    }

    fn save(&mut self) {
        self.saved.answers = self.settings.answers();
        let Some(file) = &self.file else { return };
        self.file_error =
            store::save(file, &self.saved).err().map(|error| format!("Your settings could not be saved: {error}"));
    }

    fn open_meter(&mut self, meter: Meter, window: &mut Window, cx: &mut Context<Self>) {
        self.meter = meter;
        self.in_settings = false;
        self.create_inputs(options(meter).into_iter().map(|option| (meter, option)).collect(), window, cx);
        self.warnings.clear();
        self.show_rows(Vec::new(), cx);
        self.calculate(Duration::ZERO, cx);
    }

    fn open_settings(&mut self, window: &mut Window, cx: &mut Context<Self>) {
        self.in_settings = true;
        self.create_inputs(manual_options(), window, cx);
        cx.notify();
    }

    fn create_inputs(&mut self, options: Vec<(Meter, Opt)>, window: &mut Window, cx: &mut Context<Self>) {
        self.inputs = options
            .into_iter()
            .filter(|(_, option)| !option.is_toggle() && segments(option).is_none())
            .map(|(meter, option)| (id(meter, option.key), self.input(meter, option, window, cx)))
            .collect();
    }

    /// The value in effect when the input is empty, or what it accepts.
    fn placeholder(&self, meter: Meter, option: &Opt) -> String {
        let value = self.settings.imported(meter, option.key).or(match option.default {
            options::Default::Value(value) => Some(value),
            _ => None,
        });
        value.map_or_else(|| option.allowed(), |value| option.text(value))
    }

    fn input(&self, meter: Meter, option: Opt, window: &mut Window, cx: &mut Context<Self>) -> Field {
        let answer = self.settings.is_answered(meter, option.key).then(|| self.settings.get(meter, option.key));
        let text = answer.flatten().map(|value| option.text(value)).unwrap_or_default();
        let (low, high) = match option.choice {
            Choice::Range(low, high) => (low.into(), high.into()),
            Choice::Number(low, high) => (low, high),
            _ => unreachable!("{} is not a number", option.key),
        };
        let placeholder = self.placeholder(meter, &option);
        let step = if high > 1_000.0 { 50_000.0 } else { 1.0 };
        let state = cx.new(|cx| {
            InputState::new(window, cx).default_value(text).placeholder(placeholder).min(low).max(high).step(step)
        });
        let changes = cx.subscribe(&state, move |this, input, event, cx| {
            if matches!(event, InputEvent::Change) {
                let text = input.read(cx).value();
                this.settings.set_text(meter, &option, &text);
                this.save();
                this.calculate(CALCULATION_DELAY, cx);
            }
        });
        Field { meter, option, state, _changes: changes }
    }

    fn set(&mut self, meter: Meter, key: &'static str, value: f64, cx: &mut Context<Self>) {
        self.settings.set(meter, key, value);
        self.save();
        self.calculate(Duration::ZERO, cx);
    }

    /// Goes back to the imported value.
    fn reset(&mut self, meter: Meter, key: &'static str, window: &mut Window, cx: &mut Context<Self>) {
        self.settings.reset(meter, key);
        if let Some(field) = self.inputs.get(&id(meter, key)) {
            field.state.update(cx, |input, cx| input.set_value("", window, cx));
        }
        self.save();
        self.calculate(Duration::ZERO, cx);
    }

    fn show_rows(&mut self, rows: Vec<Row>, cx: &mut Context<Self>) {
        let action = self.meter.action();
        self.table.update(cx, |table, cx| {
            table.delegate_mut().set_rows(action, rows);
            table.refresh(cx);
            cx.notify();
        });
    }

    fn calculate(&mut self, delay: Duration, cx: &mut Context<Self>) {
        cx.notify();
        let setup = match self.settings.setup(self.meter) {
            Ok(setup) => setup,
            Err(message) => {
                self.message = Some(message);
                self.calculation = None;
                self.magic_find = None;
                self.show_rows(Vec::new(), cx);
                return;
            }
        };
        self.message = None;
        self.magic_find = setup.final_magic_find();
        let prices = self.prices.clone();
        self.calculation = Some(cx.spawn(async move |this, cx| {
            cx.background_executor().timer(delay).await;
            let (rows, warnings) = cx
                .background_executor()
                .spawn(async move {
                    let quote = prices.quote(&setup.drops());
                    (compare(&setup, &quote.prices), quote.warnings)
                })
                .await;
            // Fails when the window was closed in the meantime.
            let _ = this.update(cx, |this, cx| {
                this.calculation = None;
                this.warnings = warnings;
                this.show_rows(rows, cx);
                cx.notify();
            });
        }));
    }

    fn meter_button(&self, name: &'static str, meter: Meter, label: String, cx: &Context<Self>) -> Button {
        Button::new(name)
            .ghost()
            .small()
            .label(label)
            .accessibility_label(meter_title(name, meter))
            .selected(meter == self.meter && !self.in_settings)
            .on_click(cx.listener(move |this, _, window, cx| this.open_meter(meter, window, cx)))
    }

    fn meter_list(&self, cx: &Context<Self>) -> impl IntoElement {
        let heading = |text: &'static str| {
            div()
                .pt_3()
                .pb_1()
                .px_2()
                .text_xs()
                .font_weight(FontWeight::SEMIBOLD)
                .text_color(cx.theme().muted_foreground)
                .child(text)
        };
        let buttons = |wanted: fn(&str, Meter) -> bool, label: fn(&str, Meter) -> String| {
            meters()
                .into_iter()
                .filter(move |(name, meter)| wanted(name, *meter))
                .map(move |(name, meter)| self.meter_button(name, meter, label(name, meter), cx))
                .collect::<Vec<_>>()
        };
        let rows =
            |buttons: Vec<Button>| v_flex().children(buttons.into_iter().map(|button| button.w_full().justify_start()));
        let grid = |buttons: Vec<Button>| {
            h_flex().flex_wrap().gap_1().px_1().children(buttons.into_iter().map(|button| button.w(px(40.))))
        };
        let floor_label = |name: &str, _: Meter| name.to_uppercase();
        div()
            .w(px(190.))
            .flex_none()
            .h_full()
            .bg(cx.theme().sidebar)
            .border_r_1()
            .border_color(cx.theme().border)
            .child(
                v_flex()
                    .size_full()
                    .p_2()
                    .child(heading("SLAYER"))
                    .child(rows(buttons(|_, meter| matches!(meter, Meter::Slayer(_)), |name, _| capitalized(name))))
                    .child(heading("CATACOMBS"))
                    .child(grid(buttons(
                        |name, meter| matches!(meter, Meter::Catacombs(_)) && name.starts_with('f'),
                        floor_label,
                    )))
                    .child(heading("MASTER MODE"))
                    .child(grid(buttons(
                        |name, meter| matches!(meter, Meter::Catacombs(_)) && name.starts_with('m'),
                        floor_label,
                    )))
                    .child(heading("MINING AND ENCHANTING"))
                    .child(rows(buttons(
                        |_, meter| !matches!(meter, Meter::Slayer(_) | Meter::Catacombs(_)),
                        meter_title,
                    )))
                    .child(
                        div().mt_3().pt_2().border_t_1().border_color(cx.theme().border).child(
                            Button::new("settings")
                                .ghost()
                                .small()
                                .w_full()
                                .justify_start()
                                .icon(IconName::Settings)
                                .label("Settings")
                                .selected(self.in_settings)
                                .on_click(cx.listener(|this, _, window, cx| this.open_settings(window, cx))),
                        ),
                    )
                    .overflow_y_scrollbar(),
            )
    }

    /// Tells that a value comes from the API, or lets the player go back to it.
    fn source_note(&self, meter: Meter, option: &Opt, cx: &Context<Self>) -> Option<AnyElement> {
        let key = option.key;
        let imported = option.text(self.settings.imported(meter, key)?);
        let source = if key == "pathfinder" { "the current mayor" } else { "your profile" };
        let note = h_flex().gap_2().text_xs().text_color(cx.theme().muted_foreground);
        let note = if self.settings.is_answered(meter, key) {
            note.child(format!("Set by you, {source} says {imported}")).child(
                Button::new(SharedString::from(format!("{}-{key}-reset", id(meter, key).0)))
                    .link()
                    .xsmall()
                    .label("Undo")
                    .accessibility_label(format!("{}: go back to {imported}", option.label))
                    .on_click(cx.listener(move |this, _, window, cx| this.reset(meter, key, window, cx))),
            )
        } else {
            note.child(format!("From {source}"))
        };
        Some(note.into_any_element())
    }

    fn option_control(&self, meter: Meter, option: Opt, cx: &Context<Self>) -> AnyElement {
        let key = option.key;
        let value = self.settings.value(meter, &option);
        // The settings page shows some options twice, for the Rift and for the rest of the game.
        let element = SharedString::from(format!("{}-{key}", id(meter, key).0));
        if option.is_toggle() {
            let row =
                h_flex().justify_between().gap_3().child(div().flex_1().min_w_0().text_sm().child(option.label)).child(
                    Switch::new(element).checked(value == Some(1.0)).accessibility_label(option.label).on_click(
                        cx.listener(move |this, checked, _, cx| this.set(meter, key, f64::from(*checked), cx)),
                    ),
                );
            return v_flex().gap_1().child(row).children(self.source_note(meter, &option, cx)).into_any_element();
        }

        let lowest_tier = (key == "highest_tier").then(|| self.settings.get(meter, "tier")).flatten();
        let control = match (segments(&option), self.inputs.get(&id(meter, key))) {
            (Some(segments), _) => {
                let buttons = segments.iter().map(|segment| {
                    let text = option.text(*segment);
                    Button::new(SharedString::from(format!("{element}-{segment}")))
                        .label(capitalized(&text))
                        .accessibility_label(format!("{}: {text}", option.label))
                        .selected(value == Some(*segment))
                        .disabled(lowest_tier.is_some_and(|tier| *segment < tier))
                });
                ButtonGroup::new(element.clone())
                    .outline()
                    .small()
                    .children(buttons)
                    .on_click(cx.listener(move |this, clicked: &Vec<usize>, _, cx| {
                        if let Some(index) = clicked.first() {
                            this.set(meter, key, segments[*index], cx);
                        }
                    }))
                    .into_any_element()
            }
            (None, Some(field)) => {
                NumberInput::new(&field.state).small().accessibility_label(option.label).into_any_element()
            }
            (None, None) => unreachable!("{key} has no input"),
        };
        let error = self.settings.error(meter, key).map(str::to_string);
        v_flex()
            .gap_1()
            .child(div().text_sm().child(option.label))
            .child(control)
            .children(self.source_note(meter, &option, cx))
            .children(error.map(|error| div().text_xs().text_color(cx.theme().danger).child(error)))
            .into_any_element()
    }

    fn setup_panel(&self, cx: &Context<Self>) -> impl IntoElement {
        let options = self.settings.visible_options(self.meter);
        let (bonuses, main): (Vec<_>, Vec<_>) = options.into_iter().partition(|option| option.magic_find.is_some());
        let has_bonuses = !bonuses.is_empty();
        div().w(px(310.)).flex_none().h_full().border_r_1().border_color(cx.theme().border).child(
            v_flex()
                .size_full()
                .p_4()
                .gap_4()
                .children(main.into_iter().map(|option| self.option_control(self.meter, option, cx)))
                .when(has_bonuses, |panel| {
                    panel.child(
                        div()
                            .pt_2()
                            .border_t_1()
                            .border_color(cx.theme().border)
                            .text_sm()
                            .font_weight(FontWeight::SEMIBOLD)
                            .child("Magic Find bonuses not shown in /stats"),
                    )
                })
                .children(bonuses.into_iter().map(|option| self.option_control(self.meter, option, cx)))
                .overflow_y_scrollbar(),
        )
    }

    fn summary(&self, cx: &Context<Self>) -> impl IntoElement {
        let action = self.meter.action();
        let muted = cx.theme().muted_foreground;
        let results = self.table.read(cx).delegate();
        let (headline, details) = match (&self.message, results.best()) {
            (Some(message), _) => (message.clone(), String::new()),
            (None, Some(best)) => (
                best.name.to_string(),
                format!(
                    "{} coins more per {action} than without the meter · drops every {} {} · {}",
                    number(best.gain, 0),
                    number(best.actions_per_drop, 1),
                    plural(action),
                    match best.meter_use {
                        MeterUse::Always => "keep it selected".to_string(),
                        MeterUse::WhenFull => "select it only when the meter is full".to_string(),
                        MeterUse::UpTo(exp) => format!(
                            "keep it selected up to {} EXP, deselect it, and select it again when the meter is full",
                            number(exp, 0)
                        ),
                    },
                ),
            ),
            (None, None) if results.is_empty() => ("Calculating…".into(), "Getting the latest prices".into()),
            (None, None) => ("No item is worth selecting".into(), "None of them has a price right now".into()),
        };
        let has_best = self.message.is_none() && results.best().is_some();
        v_flex()
            .gap_1()
            .when(has_best, |summary| summary.child(div().text_sm().text_color(muted).child("Select this item")))
            .child(
                div()
                    .text_2xl()
                    .font_weight(FontWeight::SEMIBOLD)
                    .when(has_best, |headline| headline.text_color(cx.theme().success))
                    .child(headline),
            )
            .when(!details.is_empty(), |summary| summary.child(div().text_sm().text_color(muted).child(details)))
            .children(
                self.magic_find.map(|magic_find| {
                    div().text_sm().text_color(muted).child(format!("Final Magic Find: {magic_find}"))
                }),
            )
    }

    fn results_panel(&self, cx: &Context<Self>) -> impl IntoElement {
        let name = meters().into_iter().find(|(_, meter)| *meter == self.meter).map_or("", |(name, _)| name);
        let has_rows = !self.table.read(cx).delegate().is_empty();
        v_flex()
            .flex_1()
            .min_w_0()
            .h_full()
            .p_4()
            .gap_4()
            .child(
                h_flex()
                    .justify_between()
                    .child(div().text_lg().font_weight(FontWeight::SEMIBOLD).child(meter_title(name, self.meter)))
                    .child(
                        Button::new("refresh")
                            .outline()
                            .small()
                            .icon(IconName::RefreshCw)
                            .label("Refresh prices")
                            .loading(self.calculation.is_some())
                            .disabled(self.message.is_some())
                            .on_click(cx.listener(|this, _, _, cx| {
                                this.prices.refresh();
                                this.calculate(Duration::ZERO, cx);
                            })),
                    ),
            )
            .child(self.summary(cx))
            .children(
                (!self.warnings.is_empty()).then(|| Alert::warning("price-warnings", self.warnings.join("\n")).small()),
            )
            .when(has_rows, |panel| {
                panel.child(div().flex_1().min_h_0().child(DataTable::new(&self.table).stripe(true).small()))
            })
    }
}

impl Render for Calculator {
    fn render(&mut self, _: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        v_flex()
            .size_full()
            .bg(cx.theme().background)
            .text_color(cx.theme().foreground)
            .child(TitleBar::new().child(div().text_sm().child("RNG Meter Calculator")))
            .children(self.file_error.clone().map(|error| Alert::warning("file-error", error).small()))
            .child(h_flex().flex_1().min_h_0().items_start().child(self.meter_list(cx)).map(|page| {
                if self.in_settings {
                    page.child(self.settings_page(cx))
                } else {
                    page.child(self.setup_panel(cx)).child(self.results_panel(cx))
                }
            }))
    }
}

fn main() {
    gpui_kit::application().with_assets(gpui_kit::assets::Assets).run(|cx| {
        gpui_kit::init(cx);
        let options = WindowOptions {
            window_bounds: Some(WindowBounds::centered(None, size(px(1390.), px(860.)), cx)),
            window_min_size: Some(size(px(960.), px(560.))),
            ..TitleBar::window_options()
        };
        gpui_kit::open_window(options, cx, |window, cx| {
            window.set_window_title("RNG Meter Calculator");
            cx.new(|cx| Calculator::new(window, cx))
        })
        .detach_and_log_err(cx);
    });
}
