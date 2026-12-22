//! The page with what is the same for all meters: theme, account and what the API cannot tell.

use std::collections::HashMap;

use gpui_kit::component::alert::Alert;
use gpui_kit::component::button::{Button, ButtonGroup, ButtonVariants as _};
use gpui_kit::component::input::{Input, InputContentType, InputState};
use gpui_kit::component::link::Link;
use gpui_kit::component::scroll::ScrollableElement as _;
use gpui_kit::component::{ActiveTheme as _, Disableable as _, Selectable as _, Sizable as _, h_flex, v_flex};
use gpui_kit::prelude::FluentBuilder as _;
use gpui_kit::*;
use rng_meter::profile;

use crate::Calculator;
use crate::appearance::Appearance;
use crate::settings::{id, manual_options};
use crate::store::Profile;

/// Name of the API key in the system's credential store.
const CREDENTIAL: &str = "rng-meter-calculator/hypixel-api-key";
const API_KEY_PAGE: &str = "https://developer.hypixel.net";

pub struct Account {
    username: Entity<InputState>,
    api_key: Entity<InputState>,
    has_saved_key: bool,
    /// The running request; replacing it drops the previous one.
    request: Option<Task<()>>,
    error: Option<String>,
}

impl Account {
    pub fn new(username: &str, window: &mut Window, cx: &mut Context<Calculator>) -> Self {
        let username = username.to_string();
        Self {
            username: cx
                .new(|cx| InputState::new(window, cx).default_value(username).placeholder("Minecraft username")),
            api_key: cx.new(|cx| InputState::new(window, cx).masked(true).placeholder("Hypixel API key")),
            has_saved_key: false,
            request: None,
            error: None,
        }
    }
}

fn scope_title(scope: &str) -> &'static str {
    match scope {
        "slayers" => "All slayers, except Vampire",
        "zombie" => "Zombie Slayer",
        "spider" => "Spider Slayer",
        "wolf" => "Wolf Slayer",
        "enderman" => "Enderman Slayer",
        "blaze" => "Blaze Slayer",
        "vampire" => "Vampire Slayer",
        "catacombs" => "Catacombs",
        "nucleus" => "Crystal Nucleus",
        "corpses" => "Frozen Corpses",
        "experimentation" => "Experimentation Table",
        _ => "All meters",
    }
}

impl Calculator {
    /// Gets the saved API key, then what changed in the profile since the last time.
    pub fn load_account(&mut self, window: &mut Window, cx: &mut Context<Self>) {
        let credential = cx.read_credentials(CREDENTIAL);
        self.account.request = Some(cx.spawn_in(window, async move |this, cx| {
            let credential = credential.await;
            // Fails when the window was closed in the meantime.
            let _ = this.update_in(cx, |this, window, cx| {
                this.account.request = None;
                match credential {
                    Ok(Some((_, key))) => {
                        this.account.has_saved_key = true;
                        let key = String::from_utf8_lossy(&key).into_owned();
                        this.account.api_key.update(cx, |input, cx| input.set_value(key, window, cx));
                        this.import_profiles(window, cx);
                    }
                    Ok(None) => {}
                    Err(error) => this.account.error = Some(format!("The saved API key could not be read: {error}")),
                }
                cx.notify();
            });
        }));

        cx.spawn_in(window, async move |this, cx| {
            let active = cx.background_executor().spawn(async { profile::pathfinder_active() }).await;
            let _ = this.update_in(cx, |this, window, cx| {
                // Without an answer, the player can still set the perk.
                this.pathfinder = active.ok();
                this.use_profile(window, cx);
            });
        })
        .detach();
    }

    fn import_profiles(&mut self, window: &mut Window, cx: &mut Context<Self>) {
        let username = self.account.username.read(cx).value().trim().to_string();
        let api_key = self.account.api_key.read(cx).value().trim().to_string();
        self.account.error = None;
        self.account.request = Some(cx.spawn_in(window, async move |this, cx| {
            let result = cx
                .background_executor()
                .spawn({
                    let (username, api_key) = (username.clone(), api_key.clone());
                    async move { profile::fetch_profiles(&username, &api_key) }
                })
                .await;
            let saving_key = this.update_in(cx, |this, window, cx| match result {
                Ok(profiles) => {
                    this.take_profiles(&username, profiles, window, cx);
                    Ok(cx.write_credentials(CREDENTIAL, &username, api_key.as_bytes()))
                }
                Err(error) => Err(error),
            });
            // The window was closed in the meantime.
            let Ok(saving_key) = saving_key else { return };
            let result = match saving_key {
                Ok(saving) => saving.await.map_err(|error| format!("The API key could not be saved: {error}")),
                Err(error) => Err(error),
            };
            let _ = this.update(cx, |this, cx| {
                this.account.has_saved_key |= result.is_ok();
                this.account.error = result.err();
                // Drops this task, so it has to come last.
                this.account.request = None;
                cx.notify();
            });
        }));
        cx.notify();
    }

    fn take_profiles(
        &mut self,
        username: &str,
        profiles: Vec<profile::Profile>,
        window: &mut Window,
        cx: &mut Context<Self>,
    ) {
        // Keeps the chosen profile, unless it is gone or belongs to another player.
        if !profiles.iter().any(|profile| profile.id == self.saved.profile) {
            let selected = profiles.iter().find(|profile| profile.selected).or(profiles.first());
            self.saved.profile = selected.map(|profile| profile.id.clone()).unwrap_or_default();
        }
        self.saved.username = username.into();
        self.saved.profiles = profiles
            .into_iter()
            .map(|profile| Profile {
                id: profile.id,
                name: profile.name,
                values: profile.values.into_iter().map(|(meter, key, value)| (id(meter, key), value)).collect(),
            })
            .collect();
        self.use_profile(window, cx);
        self.save();
    }

    fn forget_key(&mut self, window: &mut Window, cx: &mut Context<Self>) {
        let deleting = cx.delete_credentials(CREDENTIAL);
        self.account.request = Some(cx.spawn_in(window, async move |this, cx| {
            let deleted = deleting.await;
            let _ = this.update_in(cx, |this, window, cx| {
                this.account.request = None;
                match deleted {
                    Ok(()) => {
                        this.account.has_saved_key = false;
                        this.account.api_key.update(cx, |input, cx| input.set_value("", window, cx));
                    }
                    Err(error) => this.account.error = Some(format!("The API key could not be deleted: {error}")),
                }
                cx.notify();
            });
        }));
    }

    fn section(title: &'static str, text: &'static str, cx: &Context<Self>) -> Div {
        v_flex().gap_3().child(
            v_flex()
                .gap_1()
                .child(div().text_lg().font_weight(FontWeight::SEMIBOLD).child(title))
                .child(div().text_sm().text_color(cx.theme().muted_foreground).child(text)),
        )
    }

    fn appearance_section(&self, cx: &Context<Self>) -> impl IntoElement {
        let buttons = Appearance::ALL.map(|appearance| {
            Button::new(appearance.name()).label(appearance.name()).selected(self.saved.appearance == appearance)
        });
        Self::section("Theme", "OLED is the dark theme on pure black.", cx).child(
            ButtonGroup::new("theme").outline().small().children(buttons).on_click(cx.listener(
                |this, clicked: &Vec<usize>, _, cx| {
                    if let Some(index) = clicked.first() {
                        this.saved.appearance = Appearance::ALL[*index];
                        this.saved.appearance.apply(cx);
                        this.save();
                        cx.notify();
                    }
                },
            )),
        )
    }

    fn account_section(&self, cx: &Context<Self>) -> impl IntoElement {
        let account = &self.account;
        let busy = account.request.is_some();
        let field = |label: &'static str, input: Input| {
            v_flex().gap_1().w(px(320.)).child(div().text_sm().child(label)).child(input.aria_label(label))
        };
        let profiles = self.saved.profiles.iter().map(|profile| {
            Button::new(SharedString::from(profile.id.clone()))
                .label(profile.name.clone())
                .accessibility_label(format!("Profile {}", profile.name))
                .selected(profile.id == self.saved.profile)
        });
        Self::section(
            "Account",
            "Imports your slayer levels, shard levels, perks, pets and accessories from Hypixel each time the \
             calculator starts. What you set yourself always wins.",
            cx,
        )
        .child(field("Minecraft username", Input::new(&account.username).small()))
        .child(field(
            "Hypixel API key",
            Input::new(&account.api_key).small().mask_toggle().content_type(InputContentType::Password),
        ))
        .child(
            h_flex()
                .gap_1()
                .text_sm()
                .text_color(cx.theme().muted_foreground)
                .child("Kept in your system's credential store, not in the settings file.")
                .child(Link::new("api-key-page").href(API_KEY_PAGE).child("Get a key")),
        )
        .child(
            h_flex()
                .gap_2()
                .child(
                    Button::new("import")
                        .primary()
                        .small()
                        .label("Save and import")
                        .loading(busy)
                        .disabled(busy)
                        .on_click(cx.listener(|this, _, window, cx| this.import_profiles(window, cx))),
                )
                .when(account.has_saved_key, |row| {
                    row.child(
                        Button::new("forget-key")
                            .outline()
                            .small()
                            .label("Forget API key")
                            .disabled(busy)
                            .on_click(cx.listener(|this, _, window, cx| this.forget_key(window, cx))),
                    )
                }),
        )
        .children(account.error.clone().map(|error| Alert::error("account-error", error).small()))
        .when(!self.saved.profiles.is_empty(), |section| {
            section.child(v_flex().gap_1().child(div().text_sm().child("SkyBlock profile")).child(
                ButtonGroup::new("profile").outline().small().children(profiles).on_click(cx.listener(
                    |this, clicked: &Vec<usize>, window, cx| {
                        if let Some(profile) = clicked.first().and_then(|index| this.saved.profiles.get(*index)) {
                            this.saved.profile = profile.id.clone();
                            this.use_profile(window, cx);
                            this.save();
                        }
                    },
                )),
            ))
        })
    }

    fn manual_section(&self, cx: &Context<Self>) -> impl IntoElement {
        let mut section = Self::section(
            "What Hypixel can't tell",
            "Used by every meter that needs it. You can also change these values next to the results.",
            cx,
        );
        let mut scope = "";
        for (meter, option) in manual_options() {
            let option_scope = id(meter, option.key).0;
            if option_scope != scope {
                scope = option_scope;
                section = section
                    .child(div().pt_2().text_sm().font_weight(FontWeight::SEMIBOLD).child(scope_title(option_scope)));
            }
            section = section.child(self.option_control(meter, option, cx));
        }
        section
    }

    pub fn settings_page(&self, cx: &Context<Self>) -> impl IntoElement {
        div().flex_1().min_w_0().h_full().child(
            v_flex()
                .size_full()
                .p_6()
                .child(
                    v_flex()
                        .w_full()
                        .max_w(px(560.))
                        .gap_8()
                        .child(self.appearance_section(cx))
                        .child(self.account_section(cx))
                        .child(self.manual_section(cx)),
                )
                .overflow_y_scrollbar(),
        )
    }

    /// Takes the values of the chosen profile and of the current mayor.
    pub fn use_profile(&mut self, window: &mut Window, cx: &mut Context<Self>) {
        let mut values = self.saved.current_profile().map_or_else(HashMap::new, |profile| profile.values.clone());
        values.extend(self.pathfinder.map(|active| (("slayers", "pathfinder"), f64::from(active))));
        self.settings.import(values);
        for field in self.inputs.values() {
            let placeholder = self.placeholder(field.meter, &field.option);
            field.state.update(cx, |input, cx| input.set_placeholder(placeholder, window, cx));
        }
        self.calculate(std::time::Duration::ZERO, cx);
    }
}
