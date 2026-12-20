//! Conventional BM25 baseline for offline ranking comparisons.
//!
//! This is deliberately separate from the simpler lexical baseline used by the
//! prototype UI. Ranking improvements must be measured on frozen fixtures.

use crate::{tokenize, Work};

#[derive(Clone, Copy, Debug)]
pub struct Bm25Config {
    pub k1: f64,
    pub b: f64,
    /// Multiplier applied to term frequency in the title field.
    pub title_boost: f64,
}

impl Default for Bm25Config {
    fn default() -> Self {
        Self { k1: 1.2, b: 0.75, title_boost: 2.0 }
    }
}

#[derive(Clone, Copy, Debug)]
pub struct RankedWork<'a> {
    pub work: &'a Work,
    pub score: f64,
}

/// Rank works with a small field-aware BM25 baseline.
///
/// Title terms receive a configurable frequency multiplier. The corpus is
/// supplied by the caller so the same frozen snapshot can be used for every
/// algorithm comparison. Invalid parameters return an empty result.
pub fn bm25_search<'a>(
    works: &'a [Work],
    query: &str,
    config: Bm25Config,
) -> Vec<RankedWork<'a>> {
    if works.is_empty()
        || !config.k1.is_finite()
        || !config.b.is_finite()
        || !config.title_boost.is_finite()
        || config.k1 <= 0.0
        || !(0.0..=1.0).contains(&config.b)
        || config.title_boost <= 0.0
    {
        return Vec::new();
    }

    let query_terms = tokenize(query);
    if query_terms.is_empty() {
        return Vec::new();
    }

    let documents = works
        .iter()
        .map(|work| {
            let title_terms = tokenize(work.title);
            let body_text = format!("{} {}", work.synopsis, work.tags.join(" "));
            let body_terms = tokenize(&body_text);
            let document_length = title_terms.len() + body_terms.len();
            (title_terms, body_terms, document_length)
        })
        .collect::<Vec<_>>();

    let average_length = documents.iter().map(|doc| doc.2 as f64).sum::<f64>()
        / documents.len() as f64;
    if average_length <= 0.0 {
        return Vec::new();
    }

    let mut ranked = Vec::new();
    for (index, work) in works.iter().enumerate() {
        let (title_terms, body_terms, document_length) = &documents[index];
        let mut score = 0.0;

        for term in &query_terms {
            let document_frequency = documents.iter().filter(|(title, body, _)| {
                title.iter().any(|candidate| candidate == term)
                    || body.iter().any(|candidate| candidate == term)
            }).count();
            if document_frequency == 0 {
                continue;
            }

            let title_frequency = title_terms.iter().filter(|candidate| *candidate == term).count() as f64;
            let body_frequency = body_terms.iter().filter(|candidate| *candidate == term).count() as f64;
            let term_frequency = title_frequency * config.title_boost + body_frequency;
            if term_frequency == 0.0 {
                continue;
            }

            let corpus_size = documents.len() as f64;
            let df = document_frequency as f64;
            let inverse_document_frequency = (1.0 + (corpus_size - df + 0.5) / (df + 0.5)).ln();
            let length_norm = config.k1
                * (1.0 - config.b + config.b * (*document_length as f64 / average_length));
            score += inverse_document_frequency
                * (term_frequency * (config.k1 + 1.0))
                / (term_frequency + length_norm);
        }

        if score > 0.0 {
            ranked.push(RankedWork { work, score });
        }
    }

    ranked.sort_by(|left, right| {
        right.score.partial_cmp(&left.score)
            .unwrap_or(std::cmp::Ordering::Equal)
            .then_with(|| left.work.title.cmp(right.work.title))
    });
    ranked
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::SAMPLE_CATALOG;

    #[test]
    fn empty_query_returns_no_results() {
        assert!(bm25_search(&SAMPLE_CATALOG, " ", Bm25Config::default()).is_empty());
    }

    #[test]
    fn exact_title_is_retrieved() {
        let results = bm25_search(&SAMPLE_CATALOG, "The Quiet Signal", Bm25Config::default());
        assert_eq!(results.first().map(|hit| hit.work.id), Some("lm.work.001"));
    }

    #[test]
    fn title_boost_is_configurable() {
        let low = bm25_search(&SAMPLE_CATALOG, "space", Bm25Config { title_boost: 0.25, ..Bm25Config::default() });
        let high = bm25_search(&SAMPLE_CATALOG, "space", Bm25Config { title_boost: 5.0, ..Bm25Config::default() });
        assert!(!low.is_empty());
        assert!(!high.is_empty());
    }

    #[test]
    fn invalid_parameters_fail_closed() {
        assert!(bm25_search(&SAMPLE_CATALOG, "space", Bm25Config { b: 1.5, ..Bm25Config::default() }).is_empty());
        assert!(bm25_search(&SAMPLE_CATALOG, "space", Bm25Config { k1: 0.0, ..Bm25Config::default() }).is_empty());
    }

    #[test]
    fn result_order_is_deterministic() {
        let first = bm25_search(&SAMPLE_CATALOG, "space science", Bm25Config::default());
        let second = bm25_search(&SAMPLE_CATALOG, "space science", Bm25Config::default());
        assert_eq!(first.iter().map(|hit| hit.work.id).collect::<Vec<_>>(),
                   second.iter().map(|hit| hit.work.id).collect::<Vec<_>>());
    }
}
