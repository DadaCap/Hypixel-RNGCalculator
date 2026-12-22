//! The light, dark and OLED themes.

use std::rc::Rc;

use gpui_kit::component::{Theme, ThemeMode, ThemeRegistry};
use gpui_kit::{App, SharedString};

#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Appearance {
    Light,
    #[default]
    Dark,
    /// The dark theme on pure black, which turns off the pixels of OLED screens.
    Oled,
}

impl Appearance {
    pub const ALL: [Self; 3] = [Self::Light, Self::Dark, Self::Oled];

    /// Also the name in the settings file.
    pub fn name(self) -> &'static str {
        match self {
            Self::Light => "Light",
            Self::Dark => "Dark",
            Self::Oled => "OLED",
        }
    }

    pub fn apply(self, cx: &mut App) {
        let mut dark = ThemeRegistry::global(cx).default_dark_theme().clone();
        if self == Self::Oled {
            let theme = Rc::make_mut(&mut dark);
            theme.name = self.name().into();
            theme.is_default = false;
            let colors = &mut theme.colors;
            for color in [
                &mut colors.background,
                &mut colors.sidebar,
                &mut colors.title_bar,
                &mut colors.table,
                &mut colors.table_head,
                &mut colors.list,
                &mut colors.list_head,
                &mut colors.popover,
                &mut colors.group_box,
                &mut colors.tab_active,
                &mut colors.tab_bar,
                &mut colors.status_bar,
            ] {
                *color = Some(SharedString::new_static("#000000"));
            }
        }
        Theme::global_mut(cx).dark_theme = dark;
        Theme::change(if self == Self::Light { ThemeMode::Light } else { ThemeMode::Dark }, None, cx);
    }
}

#[cfg(test)]
mod tests {
    use gpui_kit::component::ActiveTheme as _;
    use gpui_kit::{TestAppContext, black};

    use super::Appearance;

    #[gpui_kit::test]
    fn oled_is_pure_black_and_the_others_are_not(cx: &mut TestAppContext) {
        cx.update(|cx| {
            gpui_kit::init(cx);
            for appearance in [Appearance::Oled, Appearance::Dark, Appearance::Light, Appearance::Oled] {
                appearance.apply(cx);
                let theme = cx.theme();
                assert_eq!(theme.mode.is_dark(), appearance != Appearance::Light);
                for color in [theme.background, theme.sidebar, theme.title_bar, theme.table] {
                    assert_eq!(color == black(), appearance == Appearance::Oled, "{appearance:?}");
                }
            }
        });
    }
}
