import { useCallback, useEffect, useState } from "react";
import { useSelector } from "react-redux";

import api from "../api";


export default function Keywords() {
    const [keywords, setKeywords] = useState([]);
    const [word, setWord] = useState("");
    const [definition, setDefinition] = useState("");
    const [category, setCategory] = useState("");
    const [search, setSearch] = useState("");
    const [message, setMessage] = useState("");
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);
    const [editingId, setEditingId] = useState(null);

    const user = useSelector(state => state.auth.user);
    const role = user?.role;

    // const canEdit = Boolean(user); // or check ownership / role if your backend enforces it
    const canReview = ["coordinator", "administrator"].includes(role);

    const loadKeywords = useCallback(async () => {
        setLoading(true);
        setError("");

        try {
            const response = await api.get("/keywords", {
                params: search ? { search } : {},
            });

            setKeywords(response.data);
        } catch (err) {
            setError(
                err.response?.data?.detail ||
                "Unable to load keywords."
            );
        } finally {
            setLoading(false);
        }
    }, [search]);

    useEffect(() => {
        loadKeywords();
    }, [loadKeywords]);

    async function submitKeyword(event) {
        event.preventDefault();
        setMessage("");
        setError("");

        try {
            const payload = {
                  word, 
                  definition,
                  category: category || null,
            };
        if (editingId) {
            await api.put(`/keywords/${editingId}`, payload);
            setMessage("Keyword updated successfully.");
        } else { 
            await api.post("/keywords", payload);
            setMessage("Keyword submitted successfully.");
        }

            // setMessage("Keyword submitted successfully.");

            setWord("");
            setDefinition("");
            setCategory("");
            setEditingId(null);

            await loadKeywords();
        } catch (err) {
            setError(
                err.response?.data?.detail ||
                "Unable to submit keyword."
            );
        }
    }
    
    function startEditing(item) {
    setEditingId(item._id);
    setWord(item.word);
    setDefinition(item.definition);
    setCategory(item.category || "");
    setMessage("");
    setError("");
}

    async function decideKeyword(id, decision) {
        const comment = prompt("Enter a comment (optional):") || "";

        try {
            await api.patch(`/keywords/${id}/decision`, {
                decision,
                comment,
            });

            setMessage(`Keyword ${decision} successfully.`);
            await loadKeywords();
        } catch (err) {
            setError(
                err.response?.data?.detail ||
                "Unable to process keyword decision."
            );
        }
    }

    return (
        <main style={{ padding: "30px" }}>
            <h1>Keyword Collection</h1>

            <h2>Submit a Keyword</h2>

            <form onSubmit={submitKeyword}>
                <div>
                    <input
                        placeholder="Gojjam word"
                        value={word}
                        onChange={e => setWord(e.target.value)}
                        required
                    />
                </div>

                <div>
                    <textarea
                        placeholder="Definition"
                        value={definition}
                        onChange={e => setDefinition(e.target.value)}
                        required
                    />
                </div>

                <div>
                    <input
                        placeholder="Category"
                        value={category}
                        onChange={e => setCategory(e.target.value)}
                    />
                </div>

                <button type="submit">
                    {editingId ? "Update Keyword" : "Submit Keyword"}
                </button>
                
                {editingId && (
                   <button
                       type="button"
                       onClick={() => {
                           setEditingId(null);
                           setWord("");
                           setDefinition("");
                           setCategory("");
                       }}
                       
                   >
                       Cancel
                   </button>
                 
                 )}
                 
            </form>

            {message && <p>{message}</p>}
            {error && <p role="alert">{error}</p>}

            <hr />

            <h2>Submitted Keywords</h2>

            <input
                placeholder="Search keywords..."
                value={search}
                onChange={e => setSearch(e.target.value)}
            />

            {loading ? (
                <p>Loading keywords...</p>
            ) : (
                <table border="1" cellPadding="10">
                    <thead>
    <tr>
        <th>Word</th>
        <th>Definition</th>
        <th>Category</th>
        <th>Status</th>
        <th>Actions</th>
    </tr>
</thead>

<tbody>
    {keywords.map(item => (
        <tr key={item._id}>
            <td>{item.word}</td>
            <td>{item.definition}</td>
            <td>{item.category || "-"}</td>
            <td>{item.status}</td>

            <td>
                {item.status === "pending" && (
                    <>
                        <button
                            onClick={() => startEditing(item)}
                        >
                            Edit
                        </button>

                        {canReview && (
                            <>
                                <button
                                    onClick={() =>
                                        decideKeyword(item._id, "approved")
                                    }
                                >
                                    Approve
                                </button>

                                <button
                                    onClick={() =>
                                        decideKeyword(item._id, "rejected")
                                    }
                                >
                                    Reject
                                </button>
                            </>
                        )}
                    </>
                )}

                {item.status === "approved" && (
                    <span>Approved</span>
                )}

                {item.status === "rejected" && (
                    <span>Rejected</span>
                )}
            </td>
        </tr>
    ))}

    {keywords.length === 0 && (
        <tr>
            <td colSpan="5">No keywords found.</td>
        </tr>
    )}
</tbody>
                </table>
            )}
        </main>
    );
}
