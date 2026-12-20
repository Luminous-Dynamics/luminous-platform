use leptos::prelude::*;
use luminous_media_core::{search, Work, SAMPLE_CATALOG};

const WATCHLIST_KEY: &str = "luminous-media.watchlist.v1";

fn browser_storage() -> Option<web_sys::Storage> {
    web_sys::window()?.local_storage().ok().flatten()
}

fn load_watchlist() -> Vec<String> {
    browser_storage()
        .and_then(|storage| storage.get_item(WATCHLIST_KEY).ok().flatten())
        .map(|raw| {
            raw.lines()
                .map(str::trim)
                .filter(|id| !id.is_empty())
                .map(str::to_owned)
                .collect()
        })
        .unwrap_or_default()
}

fn persist_watchlist(ids: &[String]) {
    if let Some(storage) = browser_storage() {
        let serialized = ids.join("\n");
        let _ = storage.set_item(WATCHLIST_KEY, &serialized);
    }
}

fn saved_title<'a>(id: &str, catalog: &'a [Work]) -> Option<&'a Work> {
    catalog.iter().find(|work| work.id == id)
}

#[component]
pub fn App() -> impl IntoView {
    let (query, set_query) = signal(String::new());
    let (watchlist, set_watchlist) = signal(load_watchlist());

    Effect::new(move |_| {
        let current = watchlist.get();
        persist_watchlist(&current);
    });

    view! {
        <main class="app-shell">
            <header class="topbar">
                <div class="brand-lockup">
                    <span class="brand-mark">"L"</span>
                    <div>
                        <p class="eyebrow">"LUMINOUS / MEDIA"</p>
                        <p class="brand-name">"One place for what you watch."</p>
                    </div>
                </div>
                <span class="prototype-pill">"LOCAL PROTOTYPE"</span>
            </header>

            <section class="hero">
                <p class="eyebrow">"YOUR MEDIA, NOT ANOTHER WALLED GARDEN"</p>
                <h1>"Find something worth watching."</h1>
                <p class="hero-copy">
                    "Search one local catalog, keep your own watchlist, and see exactly what this prototype knows. No fake provider connections."
                </p>

                <label class="search-box">
                    <span class="search-icon">"⌕"</span>
                    <input
                        type="search"
                        placeholder="Search titles, themes, or descriptions"
                        prop:value=move || query.get()
                        on:input=move |event| set_query.set(event_target_value(&event))
                        aria-label="Search the local media catalog"
                    />
                    <span class="search-hint">"LOCAL"</span>
                </label>

                <p class="privacy-note">
                    <span class="status-dot"></span>
                    "Search runs locally. Your watchlist stays in this browser."
                </p>
            </section>

            <section class="content-grid">
                <section class="catalog-panel">
                    <div class="section-heading">
                        <div>
                            <p class="eyebrow">"DISCOVERY"</p>
                            <h2>"A small, honest catalog"</h2>
                        </div>
                        <span class="result-count">{move || search(&SAMPLE_CATALOG, &query.get()).len()} " results"</span>
                    </div>

                    <div class="work-grid">
                        {move || {
                            let results = search(&SAMPLE_CATALOG, &query.get());
                            if results.is_empty() {
                                view! {
                                    <div class="empty-state">
                                        <span class="empty-glyph">"⌕"</span>
                                        <h3>"No matching titles"</h3>
                                        <p>"Try a different title, theme, or keyword."</p>
                                    </div>
                                }
                                .into_any()
                            } else {
                                results
                                    .into_iter()
                                    .map(|hit| {
                                        let work = hit.work;
                                        let work_id = work.id.to_owned();
                                        let click_work_id = work_id.clone();
                                        let year = work.year;
                                        let kind = work.kind.label();
                                        let runtime = work
                                            .runtime_minutes
                                            .map(|minutes| format!("{minutes} min"))
                                            .unwrap_or_else(|| "Series / event".to_owned());
                                        let tags = work.tags.join(" · ");

                                        view! {
                                            <article class="work-card">
                                                <div class="poster-placeholder">
                                                    <span class="poster-kind">{kind}</span>
                                                    <span class="poster-title">{work.title}</span>
                                                    <span class="poster-id">{work.id}</span>
                                                </div>
                                                <div class="work-body">
                                                    <div class="work-meta">{year} " · " {runtime}</div>
                                                    <h3>{work.title}</h3>
                                                    <p class="synopsis">{work.synopsis}</p>
                                                    <p class="tag-line">{tags}</p>
                                                    <div class="offer-state">
                                                        <span class="unknown-dot"></span>
                                                        <span>"Provider availability: unknown"</span>
                                                    </div>
                                                    <button
                                                        class="save-button"
                                                        on:click=move |_| {
                                                            set_watchlist.update(|ids| {
                                                                if ids.iter().any(|id| id == &click_work_id) {
                                                                    ids.retain(|id| id != &click_work_id);
                                                                } else {
                                                                    ids.push(click_work_id.clone());
                                                                }
                                                            });
                                                        }
                                                    >
                                                        {move || {
                                                            if watchlist.get().iter().any(|id| id == &work_id) {
                                                                "✓ Saved to watchlist"
                                                            } else {
                                                                "+ Add to watchlist"
                                                            }
                                                        }}
                                                    </button>
                                                </div>
                                            </article>
                                        }
                                    })
                                    .collect_view()
                                    .into_any()
                            }
                        }}
                    </div>
                </section>

                <aside class="watchlist-panel">
                    <div class="section-heading compact">
                        <div>
                            <p class="eyebrow">"YOUR SPACE"</p>
                            <h2>"Watchlist"</h2>
                        </div>
                        <span class="result-count">{move || watchlist.get().len()}</span>
                    </div>

                    <p class="panel-copy">
                        "Owned by you. Stored locally. No provider account required."
                    </p>

                    <div class="watchlist-items">
                        {move || {
                            let ids = watchlist.get();
                            if ids.is_empty() {
                                view! {
                                    <div class="watchlist-empty">
                                        <p>"Nothing saved yet."</p>
                                        <span>"Add titles from discovery to build your list."</span>
                                    </div>
                                }
                                .into_any()
                            } else {
                                ids.iter()
                                    .filter_map(|id| saved_title(id, &SAMPLE_CATALOG))
                                    .map(|work| {
                                        let title = work.title;
                                        let id = work.id.to_owned();
                                        view! {
                                            <div class="watchlist-item">
                                                <div>
                                                    <strong>{title}</strong>
                                                    <span>{work.year}</span>
                                                </div>
                                                <button
                                                    class="remove-button"
                                                    aria-label=format!("Remove {title} from watchlist")
                                                    on:click=move |_| {
                                                        set_watchlist.update(|items| items.retain(|item| item != &id));
                                                    }
                                                >
                                                    "×"
                                                </button>
                                            </div>
                                        }
                                    })
                                    .collect_view()
                                    .into_any()
                            }
                        }}
                    </div>

                    <button
                        class="clear-button"
                        disabled=move || watchlist.get().is_empty()
                        on:click=move |_| set_watchlist.set(Vec::new())
                    >
                        "Clear local watchlist"
                    </button>

                    <div class="boundary-note">
                        <p class="eyebrow">"INTEGRATION STATUS"</p>
                        <strong>"No live providers connected"</strong>
                        <p>"Availability and entitlement are deliberately unknown until a licensed or official integration supplies evidence."</p>
                    </div>
                </aside>
            </section>

            <footer class="footer">
                <span>"Luminous Media · Research prototype"</span>
                <span>"No account credentials · No tracking · No playback proxy"</span>
            </footer>
        </main>
    }
}
