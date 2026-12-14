use makepad_widgets::*;

app_main!(App);

script_mod! {
    use mod.prelude.widgets.*

    let state = {
        status: "就绪"
        runs: 128
    }
    mod.state = state

    startup() do #(App::script_component(vm)){
        ui: Root{
            on_startup: ||{
                ui.page.render()
            }
            main_window := Window{
                pass.clear_color: theme.color_bg_app
                window.inner_size: vec2(1080, 720)
                body +: {
                    page := View{
                        width: Fill height: Fill
                        flow: Down

                        // ── 页头 ─────────────────────────────
                        SolidView{
                            width: Fill height: Fit
                            padding: theme.mspace_3{left: 28, right: 28, top: 16, bottom: 16}
                            draw_bg.color: theme.color_bg_container
                            new_batch: true
                            flow: Right spacing: theme.space_2
                            align: Align{y: 0.5}

                            Label{
                                text: "Northwind"
                                draw_text.color: theme.color_label_inner
                                draw_text.text_style: theme.font_bold{font_size: theme.font_size_4}
                            }
                            Label{
                                text: "Workspace"
                                draw_text.color: theme.color_label_inner_inactive
                                draw_text.text_style.font_size: theme.font_size_p
                            }

                            Filler{}

                            status_label := Label{
                                text: mod.state.status
                                draw_text.color: theme.color_label_inner_inactive
                                draw_text.text_style.font_size: theme.font_size_p
                            }
                            ButtonFlat{
                                text: "新建"
                            }
                        }

                        // ── 主体 ─────────────────────────────
                        body_scroll := ScrollYView{
                            width: Fill height: Fill
                            padding: theme.mspace_3{left: 28, right: 28, top: 24, bottom: 24}
                            flow: Down spacing: 18
                            new_batch: true

                            // Hero
                            RoundedView{
                                width: Fill height: Fit
                                padding: 28
                                flow: Down spacing: 12
                                new_batch: true
                                draw_bg.color: theme.color_bg_highlight_inline
                                draw_bg.border_radius: 12.0

                                Label{
                                    text: "把想法变成可交付的界面"
                                    draw_text.color: theme.color_label_inner
                                    draw_text.text_style: theme.font_bold{font_size: theme.font_size_1}
                                }
                                Label{
                                    text: "统一的设计系统、克制的动效、可编译的 Makepad 2.0 工程。"
                                    draw_text.color: theme.color_label_inner_inactive
                                    draw_text.text_style.font_size: theme.font_size_3
                                }
                                View{
                                    width: Fill height: Fit
                                    flow: Right spacing: 10
                                    padding: theme.mspace_v_2

                                    hero_cta := Button{
                                        text: "开始使用"
                                        on_click: ||{
                                            mod.state.runs += 1
                                            mod.state.status = "已运行 " + mod.state.runs + " 次"
                                            ui.status_label.set_text(mod.state.status)
                                        }
                                    }
                                    ButtonFlatter{
                                        text: "查看文档"
                                    }
                                }
                            }

                            // 指标行
                            View{
                                width: Fill height: Fit
                                flow: Right spacing: 12

                                RoundedView{
                                    width: Fill height: Fit
                                    padding: 18
                                    flow: Down spacing: 6
                                    new_batch: true
                                    draw_bg.color: theme.color_bg_container
                                    draw_bg.border_radius: 8.0

                                    Label{
                                        text: "活跃项目"
                                        draw_text.color: theme.color_label_inner_inactive
                                        draw_text.text_style.font_size: theme.font_size_p
                                    }
                                    Label{
                                        text: "24"
                                        draw_text.color: theme.color_label_inner
                                        draw_text.text_style: theme.font_bold{font_size: theme.font_size_1}
                                    }
                                }

                                RoundedView{
                                    width: Fill height: Fit
                                    padding: 18
                                    flow: Down spacing: 6
                                    new_batch: true
                                    draw_bg.color: theme.color_bg_container
                                    draw_bg.border_radius: 8.0

                                    Label{
                                        text: "本月构建"
                                        draw_text.color: theme.color_label_inner_inactive
                                        draw_text.text_style.font_size: theme.font_size_p
                                    }
                                    Label{
                                        text: "1,284"
                                        draw_text.color: theme.color_label_inner
                                        draw_text.text_style: theme.font_bold{font_size: theme.font_size_1}
                                    }
                                }

                                RoundedView{
                                    width: Fill height: Fit
                                    padding: 18
                                    flow: Down spacing: 6
                                    new_batch: true
                                    draw_bg.color: theme.color_bg_container
                                    draw_bg.border_radius: 8.0

                                    Label{
                                        text: "平均耗时"
                                        draw_text.color: theme.color_label_inner_inactive
                                        draw_text.text_style.font_size: theme.font_size_p
                                    }
                                    Label{
                                        text: "1.8s"
                                        draw_text.color: theme.color_highlight
                                        draw_text.text_style: theme.font_bold{font_size: theme.font_size_1}
                                    }
                                }
                            }

                            // 最近活动
                            RoundedView{
                                width: Fill height: Fit
                                padding: 18
                                flow: Down spacing: 12
                                new_batch: true
                                draw_bg.color: theme.color_bg_container
                                draw_bg.border_radius: 8.0

                                Label{
                                    text: "最近活动"
                                    draw_text.color: theme.color_label_inner
                                    draw_text.text_style: theme.font_bold{font_size: theme.font_size_4}
                                }

                                View{
                                    width: Fill height: Fit
                                    flow: Right spacing: 10
                                    align: Align{y: 0.5}
                                    Label{
                                        width: Fill
                                        text: "首页改版 · 设计系统已锁定"
                                        draw_text.color: theme.color_label_inner
                                        draw_text.text_style.font_size: theme.font_size_p
                                    }
                                    Label{
                                        text: "2 分钟前"
                                        draw_text.color: theme.color_label_inner_inactive
                                        draw_text.text_style.font_size: theme.font_size_code
                                    }
                                }
                                View{
                                    width: Fill height: Fit
                                    flow: Right spacing: 10
                                    align: Align{y: 0.5}
                                    Label{
                                        width: Fill
                                        text: "数据看板 · 新增空状态"
                                        draw_text.color: theme.color_label_inner
                                        draw_text.text_style.font_size: theme.font_size_p
                                    }
                                    Label{
                                        text: "18 分钟前"
                                        draw_text.color: theme.color_label_inner_inactive
                                        draw_text.text_style.font_size: theme.font_size_code
                                    }
                                }
                                View{
                                    width: Fill height: Fit
                                    flow: Right spacing: 10
                                    align: Align{y: 0.5}
                                    Label{
                                        width: Fill
                                        text: "设置页 · 明暗主题校准"
                                        draw_text.color: theme.color_label_inner
                                        draw_text.text_style.font_size: theme.font_size_p
                                    }
                                    Label{
                                        text: "1 小时前"
                                        draw_text.color: theme.color_label_inner_inactive
                                        draw_text.text_style.font_size: theme.font_size_code
                                    }
                                }
                            }
                        }

                        // ── 页脚 ─────────────────────────────
                        SolidView{
                            width: Fill height: Fit
                            padding: theme.mspace_3{left: 28, right: 28, top: 12, bottom: 12}
                            draw_bg.color: theme.color_bg_container
                            new_batch: true
                            flow: Right spacing: theme.space_2
                            align: Align{y: 0.5}

                            Label{
                                text: "Makepad 2.0"
                                draw_text.color: theme.color_label_inner_inactive
                                draw_text.text_style.font_size: theme.font_size_code
                            }
                            Filler{}
                            Label{
                                text: "本地预览"
                                draw_text.color: theme.color_label_inner_inactive
                                draw_text.text_style.font_size: theme.font_size_code
                            }
                        }
                    }
                }
            }
        }
    }
}

impl App {
    fn run(vm: &mut ScriptVm) -> Self {
        makepad_widgets::theme_mod(vm);
        script_eval!(vm, {
            mod.theme = mod.themes.dark
        });
        makepad_widgets::widgets_mod(vm);
        App::from_script_mod(vm, self::script_mod)
    }
}

#[derive(Script, ScriptHook)]
pub struct App {
    #[live]
    ui: WidgetRef,
}

impl MatchEvent for App {
    fn handle_actions(&mut self, _cx: &mut Cx, _actions: &Actions) {}
}

impl AppMain for App {
    fn handle_event(&mut self, cx: &mut Cx, event: &Event) {
        self.match_event(cx, event);
        self.ui.handle_event(cx, event, &mut Scope::empty());
    }
}
