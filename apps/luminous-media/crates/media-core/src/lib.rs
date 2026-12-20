pub mod identity;
pub mod ranking;

//! Small, provider-neutral domain core for Luminous Media.
//! This crate never fetches provider data or plays protected streams.

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum WorkKind { Film, Series, Documentary, LiveEvent }

impl WorkKind {
    pub const fn label(self) -> &'static str {
        match self {
            Self::Film => "Film",
            Self::Series => "Series",
            Self::Documentary => "Documentary",
            Self::LiveEvent => "Live event",
        }
    }
}

#[derive(Clone, Copy, Debug)]
pub struct Work {
    pub id: &'static str,
    pub title: &'static str,
    pub year: u16,
    pub kind: WorkKind,
    pub synopsis: &'static str,
    pub tags: &'static [&'static str],
    pub runtime_minutes: Option<u16>,
}

pub const SAMPLE_CATALOG: [Work; 6] = [
    Work { id: "lm.work.001", title: "The Quiet Signal", year: 2024, kind: WorkKind::Film, synopsis: "A radio astronomer receives a pattern that changes a remote research station.", tags: &["science fiction", "mystery", "space", "slow burn"], runtime_minutes: Some(112) },
    Work { id: "lm.work.002", title: "Orbit of Ash", year: 2025, kind: WorkKind::Series, synopsis: "A small repair crew keeps a failing orbital habitat alive after a long evacuation.", tags: &["science fiction", "drama", "space", "survival"], runtime_minutes: None },
    Work { id: "lm.work.003", title: "The Last Greenhouse", year: 2023, kind: WorkKind::Documentary, synopsis: "Communities experiment with resilient food systems in a changing climate.", tags: &["documentary", "climate", "food", "community"], runtime_minutes: Some(88) },
    Work { id: "lm.work.004", title: "After the Monsoon", year: 2022, kind: WorkKind::Film, synopsis: "Two siblings rebuild a neighborhood library after a season of severe storms.", tags: &["drama", "family", "community", "hope"], runtime_minutes: Some(104) },
    Work { id: "lm.work.005", title: "Paper Kingdom", year: 2026, kind: WorkKind::Series, synopsis: "A cartographer discovers that a city map is being rewritten by its residents.", tags: &["mystery", "fantasy", "city", "politics"], runtime_minutes: None },
    Work { id: "lm.work.006", title: "Signal at Dawn", year: 2021, kind: WorkKind::LiveEvent, synopsis: "A fictional live observatory broadcast following a meteor shower.", tags: &["space", "science", "live", "astronomy"], runtime_minutes: None },
];

#[derive(Clone, Copy, Debug)]
pub struct SearchHit<'a> { pub work: &'a Work, pub score: u32 }

/// Deterministic lexical baseline, not semantic search or an AI recommender.
pub fn search<'a>(works: &'a [Work], query: &str) -> Vec<SearchHit<'a>> {
    let query_tokens = tokenize(query);
    if query_tokens.is_empty() { return Vec::new(); }
    let normalized_query = query_tokens.join(" ");
    let mut hits = Vec::new();

    for work in works {
        let title_tokens = tokenize(work.title);
        let normalized_title = title_tokens.join(" ");
        let synopsis_tokens = tokenize(work.synopsis);
        let tag_tokens = tokenize(&work.tags.join(" "));
        let all_tokens = title_tokens.iter()
            .chain(synopsis_tokens.iter())
            .chain(tag_tokens.iter())
            .cloned()
            .collect::<Vec<_>>();

        let matched = query_tokens.iter()
            .filter(|token| all_tokens.iter().any(|candidate| candidate == *token))
            .count();
        if matched == 0 { continue; }

        let title_matched = query_tokens.iter()
            .filter(|token| title_tokens.iter().any(|candidate| candidate == *token))
            .count();
        let mut score = (matched as u32) * 10 + (title_matched as u32) * 15;

        if normalized_title == normalized_query {
            score += 1_000;
        } else if normalized_title.starts_with(&normalized_query) {
            score += 500;
        } else if normalized_title.contains(&normalized_query) {
            score += 250;
        }
        hits.push(SearchHit { work, score });
    }

    hits.sort_by(|left, right| right.score.cmp(&left.score).then_with(|| left.work.title.cmp(right.work.title)));
    hits
}

fn tokenize(value: &str) -> Vec<String> {
    value.to_lowercase()
        .split(|character: char| !character.is_alphanumeric())
        .filter(|token| !token.is_empty())
        .map(str::to_owned)
        .collect()
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum CapabilityState { Supported, Unsupported, Unknown }

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum OfferAvailability { Available, Unavailable, Unknown }

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum DataFreshness { Current, Stale, Unknown }

#[derive(Clone, Copy, Debug)]
pub struct ProviderAdapter<'a> {
    pub provider_id: &'a str,
    pub deep_link_play: CapabilityState,
    pub allowed_https_domains: &'a [&'a str],
}

/// An offer observation is not a user entitlement.
#[derive(Clone, Copy, Debug)]
pub struct OfferObservation<'a> {
    pub work_id: &'a str,
    pub provider_id: &'a str,
    pub market_code: &'a str,
    pub availability: OfferAvailability,
    pub freshness: DataFreshness,
    pub observed_at: &'a str,
    pub launch_uri: Option<&'a str>,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum LaunchBlockReason {
    UnknownProviderCapability, UnsupportedProviderCapability, ProviderMismatch,
    MarketMismatch, OfferUnavailable, OfferUnknown, OfferStale,
    OfferFreshnessUnknown, MissingDeepLink, UnsafeLaunchUri, DomainNotAllowListed,
}

#[derive(Clone, Copy, Debug)]
pub struct LaunchApproval<'a> {
    pub work_id: &'a str,
    pub target_uri: &'a str,
    pub requires_user_confirmation: bool,
}

/// Prepare, but never execute, an external playback handoff. This does not
/// authenticate the user or prove subscription entitlement or playback success.
pub fn prepare_launch<'a>(
    adapter: &ProviderAdapter<'_>,
    offer: &OfferObservation<'a>,
    requested_market: &str,
) -> Result<LaunchApproval<'a>, LaunchBlockReason> {
    if offer.provider_id != adapter.provider_id {
        return Err(LaunchBlockReason::ProviderMismatch);
    }
    match adapter.deep_link_play {
        CapabilityState::Supported => {}
        CapabilityState::Unsupported => return Err(LaunchBlockReason::UnsupportedProviderCapability),
        CapabilityState::Unknown => return Err(LaunchBlockReason::UnknownProviderCapability),
    }
    if !offer.market_code.eq_ignore_ascii_case(requested_market) {
        return Err(LaunchBlockReason::MarketMismatch);
    }
    match offer.availability {
        OfferAvailability::Available => {}
        OfferAvailability::Unavailable => return Err(LaunchBlockReason::OfferUnavailable),
        OfferAvailability::Unknown => return Err(LaunchBlockReason::OfferUnknown),
    }
    match offer.freshness {
        DataFreshness::Current => {}
        DataFreshness::Stale => return Err(LaunchBlockReason::OfferStale),
        DataFreshness::Unknown => return Err(LaunchBlockReason::OfferFreshnessUnknown),
    }

    let target_uri = offer.launch_uri.ok_or(LaunchBlockReason::MissingDeepLink)?;
    let host = parse_allowlisted_https_host(target_uri).ok_or(LaunchBlockReason::UnsafeLaunchUri)?;
    if !adapter.allowed_https_domains.iter().any(|allowed| host.eq_ignore_ascii_case(allowed)) {
        return Err(LaunchBlockReason::DomainNotAllowListed);
    }
    Ok(LaunchApproval { work_id: offer.work_id, target_uri, requires_user_confirmation: true })
}

fn parse_allowlisted_https_host(uri: &str) -> Option<&str> {
    let remainder = uri.strip_prefix("https://")?;
    let authority = remainder.split(|c| c == '/' || c == '?' || c == '#').next()?;
    if authority.is_empty() || authority.contains('@') || authority.contains('\\') {
        return None;
    }
    let mut parts = authority.split(':');
    let host = parts.next()?;
    if let Some(port) = parts.next() {
        if port != "443" { return None; }
    }
    if parts.next().is_some() { return None; }
    if host.is_empty() || host.starts_with('.') || host.ends_with('.') || host.contains("..") || !host.is_ascii() {
        return None;
    }
    if !host.chars().all(|c| c.is_ascii_alphanumeric() || c == '.' || c == '-') {
        return None;
    }
    Some(host)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn adapter(state: CapabilityState) -> ProviderAdapter<'static> {
        ProviderAdapter { provider_id: "fixture-provider", deep_link_play: state, allowed_https_domains: &["watch.example.test"] }
    }

    fn offer() -> OfferObservation<'static> {
        OfferObservation {
            work_id: "lm.work.001", provider_id: "fixture-provider", market_code: "US",
            availability: OfferAvailability::Available, freshness: DataFreshness::Current,
            observed_at: "2026-12-20T12:00:00Z", launch_uri: Some("https://watch.example.test/title/001"),
        }
    }

    #[test]
    fn empty_query_returns_no_results() { assert!(search(&SAMPLE_CATALOG, "   ").is_empty()); }

    #[test]
    fn search_is_case_insensitive() {
        let hits = search(&SAMPLE_CATALOG, "QUIET SIGNAL");
        assert_eq!(hits.first().map(|hit| hit.work.id), Some("lm.work.001"));
    }

    #[test]
    fn exact_title_ranks_first() {
        let hits = search(&SAMPLE_CATALOG, "The Quiet Signal");
        assert_eq!(hits.first().map(|hit| hit.work.id), Some("lm.work.001"));
    }

    #[test]
    fn unicode_search_is_supported() {
        let works = [Work { id: "test.cafe", title: "Café Signals", year: 2026, kind: WorkKind::Film, synopsis: "A quiet story.", tags: &["drama"], runtime_minutes: Some(90) }];
        assert_eq!(search(&works, "café").len(), 1);
    }

    #[test]
    fn unknown_capability_blocks_handoff() {
        assert_eq!(prepare_launch(&adapter(CapabilityState::Unknown), &offer(), "US").err(), Some(LaunchBlockReason::UnknownProviderCapability));
    }

    #[test]
    fn unsupported_capability_blocks_handoff() {
        assert_eq!(prepare_launch(&adapter(CapabilityState::Unsupported), &offer(), "US").err(), Some(LaunchBlockReason::UnsupportedProviderCapability));
    }

    #[test]
    fn wrong_market_blocks_handoff() {
        assert_eq!(prepare_launch(&adapter(CapabilityState::Supported), &offer(), "GB").err(), Some(LaunchBlockReason::MarketMismatch));
    }

    #[test]
    fn stale_offer_blocks_handoff() {
        let stale = OfferObservation { freshness: DataFreshness::Stale, ..offer() };
        assert_eq!(prepare_launch(&adapter(CapabilityState::Supported), &stale, "US").err(), Some(LaunchBlockReason::OfferStale));
    }

    #[test]
    fn unknown_offer_blocks_handoff() {
        let unknown = OfferObservation { availability: OfferAvailability::Unknown, ..offer() };
        assert_eq!(prepare_launch(&adapter(CapabilityState::Supported), &unknown, "US").err(), Some(LaunchBlockReason::OfferUnknown));
    }

    #[test]
    fn userinfo_url_is_rejected() {
        let unsafe_offer = OfferObservation { launch_uri: Some("https://user:secret@watch.example.test/title/001"), ..offer() };
        assert_eq!(prepare_launch(&adapter(CapabilityState::Supported), &unsafe_offer, "US").err(), Some(LaunchBlockReason::UnsafeLaunchUri));
    }

    #[test]
    fn non_https_url_is_rejected() {
        let unsafe_offer = OfferObservation { launch_uri: Some("javascript:alert(1)"), ..offer() };
        assert_eq!(prepare_launch(&adapter(CapabilityState::Supported), &unsafe_offer, "US").err(), Some(LaunchBlockReason::UnsafeLaunchUri));
    }

    #[test]
    fn unlisted_domain_is_rejected() {
        let other = OfferObservation { launch_uri: Some("https://attacker.example/title/001"), ..offer() };
        assert_eq!(prepare_launch(&adapter(CapabilityState::Supported), &other, "US").err(), Some(LaunchBlockReason::DomainNotAllowListed));
    }

    #[test]
    fn valid_handoff_is_prepared_but_requires_confirmation() {
        let prepared = prepare_launch(&adapter(CapabilityState::Supported), &offer(), "us").expect("supported fixture");
        assert_eq!(prepared.work_id, "lm.work.001");
        assert_eq!(prepared.target_uri, "https://watch.example.test/title/001");
        assert!(prepared.requires_user_confirmation);
    }

    #[test]
    fn unavailable_offer_blocks_handoff() {
        let unavailable = OfferObservation {
            availability: OfferAvailability::Unavailable,
            ..offer()
        };
        assert_eq!(
            prepare_launch(&adapter(CapabilityState::Supported), &unavailable, "US").err(),
            Some(LaunchBlockReason::OfferUnavailable)
        );
    }

    #[test]
    fn unknown_freshness_blocks_handoff() {
        let unknown = OfferObservation {
            freshness: DataFreshness::Unknown,
            ..offer()
        };
        assert_eq!(
            prepare_launch(&adapter(CapabilityState::Supported), &unknown, "US").err(),
            Some(LaunchBlockReason::OfferFreshnessUnknown)
        );
    }

    #[test]
    fn nonstandard_port_is_rejected() {
        let unsafe_offer = OfferObservation {
            launch_uri: Some("https://watch.example.test:8443/title/001"),
            ..offer()
        };
        assert_eq!(
            prepare_launch(&adapter(CapabilityState::Supported), &unsafe_offer, "US").err(),
            Some(LaunchBlockReason::UnsafeLaunchUri)
        );
    }

    #[test]
    fn provider_mismatch_blocks_handoff() {
        let wrong = OfferObservation { provider_id: "another-provider", ..offer() };
        assert_eq!(prepare_launch(&adapter(CapabilityState::Supported), &wrong, "US").err(), Some(LaunchBlockReason::ProviderMismatch));
    }

    #[test]
    fn missing_deep_link_blocks_handoff() {
        let missing = OfferObservation { launch_uri: None, ..offer() };
        assert_eq!(prepare_launch(&adapter(CapabilityState::Supported), &missing, "US").err(), Some(LaunchBlockReason::MissingDeepLink));
    }
}
