//! Evidence-aware external identifier resolution.
//!
//! This module deliberately does not infer identity from title/year similarity.
//! A metadata importer must preserve namespaces and evidence, and ambiguity is
//! a valid outcome rather than a reason to silently merge two works.

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum IdentifierEvidence {
    SourceReported,
    CrossVerified,
    Conflicted,
    Unknown,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct IdentifierRecord {
    pub work_id: &'static str,
    pub edition_id: Option<&'static str>,
    pub namespace: &'static str,
    pub value: &'static str,
    pub evidence: IdentifierEvidence,
}

#[derive(Clone, Debug, Eq, PartialEq)]
pub enum IdentityResolution<'a> {
    NoMatch,
    Unique(&'a IdentifierRecord),
    Unverified(&'a IdentifierRecord),
    Conflicted(&'a IdentifierRecord),
    Ambiguous(Vec<&'a IdentifierRecord>),
}

/// Resolve one exact namespaced identifier.
///
/// A unique record is authoritative only when marked `CrossVerified`.
/// Multiple records remain ambiguous even if they share a title or work name.
pub fn resolve_identifier<'a>(
    records: &'a [IdentifierRecord],
    namespace: &str,
    value: &str,
) -> IdentityResolution<'a> {
    let matches = records
        .iter()
        .filter(|record| {
            record.namespace.eq_ignore_ascii_case(namespace) && record.value == value
        })
        .collect::<Vec<_>>();

    if matches.is_empty() {
        return IdentityResolution::NoMatch;
    }
    if matches.len() > 1 {
        return IdentityResolution::Ambiguous(matches);
    }

    let record = matches[0];
    match record.evidence {
        IdentifierEvidence::CrossVerified => IdentityResolution::Unique(record),
        IdentifierEvidence::Conflicted => IdentityResolution::Conflicted(record),
        IdentifierEvidence::SourceReported | IdentifierEvidence::Unknown => {
            IdentityResolution::Unverified(record)
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn source_reported_identifier_is_unverified() {
        let records = [IdentifierRecord {
            work_id: "work-a", edition_id: None, namespace: "wikidata", value: "Q123",
            evidence: IdentifierEvidence::SourceReported,
        }];
        assert!(matches!(resolve_identifier(&records, "wikidata", "Q123"),
            IdentityResolution::Unverified(record) if record.work_id == "work-a"));
    }

    #[test]
    fn cross_verified_identifier_resolves_uniquely() {
        let records = [IdentifierRecord {
            work_id: "work-b", edition_id: Some("edition-b1"), namespace: "eidr", value: "10.5240/example",
            evidence: IdentifierEvidence::CrossVerified,
        }];
        assert!(matches!(resolve_identifier(&records, "EIDR", "10.5240/example"),
            IdentityResolution::Unique(record) if record.edition_id == Some("edition-b1")));
    }

    #[test]
    fn conflicted_identifier_never_resolves_as_unique() {
        let records = [IdentifierRecord {
            work_id: "work-c", edition_id: None, namespace: "imdb", value: "tt0000001",
            evidence: IdentifierEvidence::Conflicted,
        }];
        assert!(matches!(resolve_identifier(&records, "imdb", "tt0000001"),
            IdentityResolution::Conflicted(_)));
    }

    #[test]
    fn duplicate_identifier_is_ambiguous() {
        let records = [
            IdentifierRecord { work_id: "work-a", edition_id: None, namespace: "eidr", value: "same-id", evidence: IdentifierEvidence::CrossVerified },
            IdentifierRecord { work_id: "work-b", edition_id: None, namespace: "eidr", value: "same-id", evidence: IdentifierEvidence::CrossVerified },
        ];
        assert!(matches!(resolve_identifier(&records, "eidr", "same-id"),
            IdentityResolution::Ambiguous(items) if items.len() == 2));
    }

    #[test]
    fn title_similarity_does_not_create_identifier_match() {
        let records = [IdentifierRecord {
            work_id: "work-a", edition_id: None, namespace: "wikidata", value: "Q100",
            evidence: IdentifierEvidence::CrossVerified,
        }];
        assert_eq!(resolve_identifier(&records, "wikidata", "Q101"), IdentityResolution::NoMatch);
    }
}
