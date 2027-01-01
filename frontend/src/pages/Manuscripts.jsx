import { useEffect, useState } from "react";
import { useSelector } from "react-redux";

import api from "../api";

export default function Manuscripts() {
    const user = useSelector(state => state.auth.user);

    const canSubmitManuscript =
        user?.role === "manuscript_writer";

    const canManageReservations =
        user?.role === "manuscript_writers_coordinator";

    const canCoordinateReviews =
        user?.role === "field_specialist_coordinator";

    const isReviewer =
        user?.role === "reviewer";

    const [manuscripts, setManuscripts] = useState([]);
    const [keywords, setKeywords] = useState([]);
    const [reservations, setReservations] = useState([]);
    const [reviewers, setReviewers] = useState([]);

    const [reservationError, setReservationError] = useState("");

    const [keywordId, setKeywordId] = useState("");
    const [title, setTitle] = useState("");
    const [abstract, setAbstract] = useState("");
    const [content, setContent] = useState("");

    const [selectedReviewers, setSelectedReviewers] = useState({});

    const [loading, setLoading] = useState(true);
    const [submitting, setSubmitting] = useState(false);
    const [reserving, setReserving] = useState(false);
    const [assigning, setAssigning] = useState("");

    const [loadError, setLoadError] = useState("");
    const [message, setMessage] = useState("");

    async function loadData() {
        try {
            setLoading(true);
            setLoadError("");
            setReservationError("");

            const manuscriptResponse = await api.get("/manuscripts");
            setManuscripts(manuscriptResponse.data);

            if (canSubmitManuscript) {
                const keywordResponse = await api.get(
                    "/manuscripts/approved-keywords"
                );
                setKeywords(keywordResponse.data);

                const reservationResponse = await api.get(
                    "/reservations/my"
                );
                setReservations(reservationResponse.data);

            } else if (canManageReservations) {
                setKeywords([]);

                try {
                    const reservationResponse = await api.get(
                        "/reservations"
                    );
                    setReservations(reservationResponse.data);
                } catch (error) {
                    setReservations([]);
                    setReservationError(
                        error.response?.data?.detail ||
                        "Unable to load active reservations."
                    );
                }

            } else {
                setKeywords([]);
                setReservations([]);
            }

            if (canCoordinateReviews) {
                const reviewerResponse = await api.get(
                    "/manuscripts/reviewers"
                );
                setReviewers(reviewerResponse.data);
            } else {
                setReviewers([]);
            }

        } catch (error) {
            setLoadError(
                error.response?.data?.detail ||
                "Unable to load manuscript data."
            );
        } finally {
            setLoading(false);
        }
    }

    useEffect(() => {
        loadData();
    }, [
        canSubmitManuscript,
        canManageReservations,
        canCoordinateReviews,
    ]);

    async function reserveKeyword(id) {
        try {
            setReserving(true);
            setMessage("");

            await api.post("/reservations", null, {
                params: { keyword_id: id },
            });

            setMessage("Keyword reserved successfully.");

            const reservationResponse = await api.get(
                "/reservations/my"
            );
            setReservations(reservationResponse.data);

        } catch (error) {
            setMessage(
                error.response?.data?.detail ||
                "Unable to reserve this keyword."
            );
        } finally {
            setReserving(false);
        }
    }

    async function submitManuscript(event) {
        event.preventDefault();

        try {
            setSubmitting(true);
            setMessage("");

            await api.post("/manuscripts", {
                keyword_id: keywordId,
                title,
                abstract,
                content,
            });

            setMessage("Manuscript submitted successfully.");

            setKeywordId("");
            setTitle("");
            setAbstract("");
            setContent("");

            await loadData();

        } catch (error) {
            setMessage(
                error.response?.data?.detail ||
                "Unable to submit manuscript."
            );
        } finally {
            setSubmitting(false);
        }
    }

    async function assignReviewer(manuscriptId) {
        const reviewerId = selectedReviewers[manuscriptId];

        if (!reviewerId) {
            setMessage("Please select a reviewer first.");
            return;
        }

        try {
            setAssigning(manuscriptId);
            setMessage("");

            await api.post(
                `/manuscripts/${manuscriptId}/assign`,
                null,
                {
                    params: {
                        reviewer_id: reviewerId,
                    },
                }
            );

            setMessage("Reviewer assigned successfully.");

            setSelectedReviewers(previous => {
                const updated = { ...previous };
                delete updated[manuscriptId];
                return updated;
            });

            await loadData();

        } catch (error) {
            setMessage(
                error.response?.data?.detail ||
                "Unable to assign reviewer."
            );
        } finally {
            setAssigning("");
        }
    }

    function getReviewerName(reviewerId) {
        const reviewer = reviewers.find(
            item => item._id === reviewerId
        );

        return reviewer
            ? `${reviewer.full_name} (${reviewer.email})`
            : "Assigned reviewer";
    }

    return (
        <main style={{ padding: "30px" }}>
            <h1>Manuscript Management</h1>

            {loadError && (
                <p role="alert">{loadError}</p>
            )}

            {/* MANUSCRIPT WRITER: KEYWORD RESERVATIONS */}

            {canSubmitManuscript && (
                <>
                    <h2>Approved Keywords Available for Reservation</h2>

                    {loading ? (
                        <p>Loading approved keywords...</p>
                    ) : keywords.length === 0 ? (
                        <p>
                            No approved keywords are currently available.
                        </p>
                    ) : (
                        <table border="1" cellPadding="10">
                            <thead>
                                <tr>
                                    <th>Keyword</th>
                                    <th>Definition</th>
                                    <th>Action</th>
                                </tr>
                            </thead>

                            <tbody>
                                {keywords.map(keyword => {
                                    const isReserved = reservations.some(
                                        reservation =>
                                            reservation.keyword_id ===
                                            keyword._id
                                    );

                                    return (
                                        <tr key={keyword._id}>
                                            <td>{keyword.word}</td>
                                            <td>{keyword.definition}</td>
                                            <td>
                                                {isReserved ? (
                                                    "Reserved by you"
                                                ) : (
                                                    <button
                                                        type="button"
                                                        disabled={reserving}
                                                        onClick={() =>
                                                            reserveKeyword(
                                                                keyword._id
                                                            )
                                                        }
                                                    >
                                                        Reserve
                                                    </button>
                                                )}
                                            </td>
                                        </tr>
                                    );
                                })}
                            </tbody>
                        </table>
                    )}

                    <h2>Submit Manuscript</h2>

                    {!loading &&
                        !loadError &&
                        keywords.length === 0 && (
                            <p>
                                No approved keywords are currently
                                available for manuscript submission.
                            </p>
                        )}

                    <form onSubmit={submitManuscript}>
                        <div>
                            <label htmlFor="keyword">
                                Approved Keyword
                            </label>

                            <select
                                id="keyword"
                                value={keywordId}
                                onChange={e =>
                                    setKeywordId(e.target.value)
                                }
                                required
                                disabled={
                                    loading ||
                                    keywords.length === 0
                                }
                            >
                                <option value="">
                                    Select an approved keyword
                                </option>

                                {keywords.map(keyword => (
                                    <option
                                        key={keyword._id}
                                        value={keyword._id}
                                    >
                                        {keyword.word}
                                    </option>
                                ))}
                            </select>
                        </div>

                        <div>
                            <input
                                placeholder="Manuscript Title"
                                value={title}
                                onChange={e =>
                                    setTitle(e.target.value)
                                }
                                maxLength={250}
                                required
                            />
                        </div>

                        <div>
                            <textarea
                                placeholder="Abstract"
                                value={abstract}
                                onChange={e =>
                                    setAbstract(e.target.value)
                                }
                                required
                                rows="5"
                            />
                        </div>

                        <div>
                            <textarea
                                placeholder="Manuscript Content"
                                value={content}
                                onChange={e =>
                                    setContent(e.target.value)
                                }
                                required
                                rows="10"
                            />
                        </div>

                        <button
                            type="submit"
                            disabled={
                                submitting ||
                                loading ||
                                Boolean(loadError) ||
                                keywords.length === 0
                            }
                        >
                            {submitting
                                ? "Submitting..."
                                : "Submit Manuscript"}
                        </button>
                    </form>
                </>
            )}

            {/* MANUSCRIPT WRITERS COORDINATOR: RESERVATIONS */}

            {canManageReservations && (
                <>
                    <h2>Active Keyword Reservations</h2>

                    {reservationError && (
                        <p role="alert">{reservationError}</p>
                    )}

                    {loading ? (
                        <p>Loading reservations...</p>
                    ) : reservations.length === 0 ? (
                        <p>
                            No active keyword reservations found.
                        </p>
                    ) : (
                        <table border="1" cellPadding="10">
                            <thead>
                                <tr>
                                    <th>Keyword</th>
                                    <th>Writer</th>
                                    <th>Email</th>
                                    <th>Reserved At</th>
                                    <th>Status</th>
                                </tr>
                            </thead>

                            <tbody>
                                {reservations.map(item => (
                                    <tr key={item._id}>
                                        <td>{item.keyword_word}</td>
                                        <td>{item.writer_name}</td>
                                        <td>{item.writer_email}</td>
                                        <td>
                                            {new Date(
                                                item.reserved_at
                                            ).toLocaleString()}
                                        </td>
                                        <td>{item.status}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    )}
                </>
            )}

            {/* FIELD SPECIALIST COORDINATOR: REVIEWER ASSIGNMENT */}

            {canCoordinateReviews && (
                <>
                    <h2>Submitted Manuscripts</h2>

                    {loading ? (
                        <p>Loading submitted manuscripts...</p>
                    ) : manuscripts.length === 0 ? (
                        <p>
                            No submitted manuscripts are currently
                            awaiting evaluation.
                        </p>
                    ) : (
                        <table border="1" cellPadding="10">
                            <thead>
                                <tr>
                                    <th>Manuscript Title</th>
                                    <th>Status</th>
                                    <th>Version</th>
                                    <th>Submitted At</th>
                                    <th>Assigned Reviewer</th>
                                    <th>Action</th>
                                </tr>
                            </thead>

                            <tbody>
                                {manuscripts.map(item => (
                                    <tr key={item._id}>
                                        <td>{item.title}</td>
                                        <td>{item.status}</td>
                                        <td>{item.version}</td>
                                        <td>
                                            {new Date(
                                                item.created_at
                                            ).toLocaleString()}
                                        </td>

                                        <td>
                                            {item.assigned_reviewer_id
                                                ? getReviewerName(
                                                    item.assigned_reviewer_id
                                                )
                                                : "Not assigned"}
                                        </td>

                                        <td>
                                            {item.assigned_reviewer_id ? (
                                                "Already assigned"
                                            ) : reviewers.length === 0 ? (
                                                "No active reviewers"
                                            ) : (
                                                <>
                                                    <select
                                                        value={
                                                            selectedReviewers[
                                                                item._id
                                                            ] || ""
                                                        }
                                                        onChange={e =>
                                                            setSelectedReviewers(
                                                                previous => ({
                                                                    ...previous,
                                                                    [item._id]:
                                                                        e.target.value,
                                                                })
                                                            )
                                                        }
                                                    >
                                                        <option value="">
                                                            Select reviewer
                                                        </option>

                                                        {reviewers.map(
                                                            reviewer => (
                                                                <option
                                                                    key={
                                                                        reviewer._id
                                                                    }
                                                                    value={
                                                                        reviewer._id
                                                                    }
                                                                >
                                                                    {
                                                                        reviewer.full_name
                                                                    }{" "}
                                                                    (
                                                                    {
                                                                        reviewer.email
                                                                    }
                                                                    )
                                                                </option>
                                                            )
                                                        )}
                                                    </select>

                                                    <button
                                                        type="button"
                                                        disabled={
                                                            !selectedReviewers[
                                                                item._id
                                                            ] ||
                                                            assigning ===
                                                                item._id
                                                        }
                                                        onClick={() =>
                                                            assignReviewer(
                                                                item._id
                                                            )
                                                        }
                                                    >
                                                        {assigning ===
                                                        item._id
                                                            ? "Assigning..."
                                                            : "Assign Reviewer"}
                                                    </button>
                                                </>
                                            )}
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    )}

                    {!loading && reviewers.length === 0 && (
                        <p>
                            No active reviewers are available.
                            Ask an administrator to assign reviewer
                            roles to active accounts.
                        </p>
                    )}
                </>
            )}

            {/* REVIEWER: ASSIGNED MANUSCRIPTS */}

            {isReviewer && (
                <>
                    <h2>Manuscripts Assigned to Me</h2>

                    {loading ? (
                        <p>Loading assigned manuscripts...</p>
                    ) : manuscripts.length === 0 ? (
                        <p>
                            No manuscripts have been assigned to you yet.
                        </p>
                    ) : (
                        <table border="1" cellPadding="10">
                            <thead>
                                <tr>
                                    <th>Title</th>
                                    <th>Status</th>
                                    <th>Version</th>
                                    <th>Submitted At</th>
                                    <th>Review Status</th>
                                </tr>
                            </thead>

                            <tbody>
                                {manuscripts.map(item => (
                                    <tr key={item._id}>
                                        <td>{item.title}</td>
                                        <td>{item.status}</td>
                                        <td>{item.version}</td>
                                        <td>
                                            {new Date(
                                                item.created_at
                                            ).toLocaleString()}
                                        </td>
                                        <td>
                                            {item.review_status || "Pending"}
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    )}
                </>
            )}

            {/* WRITER: OWN MANUSCRIPTS */}

            {canSubmitManuscript && (
                <>
                    <h2>My Manuscripts</h2>

                    {loading ? (
                        <p>Loading manuscripts...</p>
                    ) : manuscripts.length === 0 ? (
                        <p>
                            You have not submitted any manuscripts yet.
                        </p>
                    ) : (
                        <table border="1" cellPadding="10">
                            <thead>
                                <tr>
                                    <th>Title</th>
                                    <th>Status</th>
                                    <th>Version</th>
                                </tr>
                            </thead>

                            <tbody>
                                {manuscripts.map(item => (
                                    <tr key={item._id}>
                                        <td>{item.title}</td>
                                        <td>{item.status}</td>
                                        <td>{item.version}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    )}
                </>
            )}

            {message && (
                <p role="status">{message}</p>
            )}
        </main>
    );
}