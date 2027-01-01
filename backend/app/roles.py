"""Canonical role definitions for the Encyclopedia of Gojjam workflow."""

ADMINISTRATOR = "administrator"

KEYWORD_COLLECTION_COORDINATOR = "keyword_collection_coordinator"
KEYWORD_COLLECTOR = "keyword_collector"

MANUSCRIPT_WRITERS_COORDINATOR = "manuscript_writers_coordinator"
MANUSCRIPT_WRITER = "manuscript_writer"

FIELD_SPECIALIST_COORDINATOR = "field_specialist_coordinator"
REVIEWER = "reviewer"

CHIEF_EDITOR = "chief_editor"
ASSOCIATE_EDITOR = "associate_editor"
CONTENT_EDITOR = "content_editor"
LANGUAGE_EDITOR = "language_editor"
TECHNICAL_EDITOR = "technical_editor"

ADVISORY_BOARD_MEMBER = "advisory_board_member"

WORKFLOW_ROLES = frozenset({
    ADMINISTRATOR,
    KEYWORD_COLLECTION_COORDINATOR,
    KEYWORD_COLLECTOR,
    MANUSCRIPT_WRITERS_COORDINATOR,
    MANUSCRIPT_WRITER,
    FIELD_SPECIALIST_COORDINATOR,
    REVIEWER,
    CHIEF_EDITOR,
    ASSOCIATE_EDITOR,
    CONTENT_EDITOR,
    LANGUAGE_EDITOR,
    TECHNICAL_EDITOR,
    ADVISORY_BOARD_MEMBER,
})

# Existing registration accounts still use the legacy "collector" role.
# We will migrate this deliberately rather than silently changing account roles.
LEGACY_ROLES = frozenset({
    "collector",
    "contributor",
    "coordinator",
})
