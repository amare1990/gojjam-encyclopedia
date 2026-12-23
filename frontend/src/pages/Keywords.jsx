import { useEffect, useState } from "react";

import api from "../api";


export default function Keywords() {

    const [keywords, setKeywords] = useState([]);

    const [word, setWord] = useState("");
    const [definition, setDefinition] = useState("");
    const [category, setCategory] = useState("");

    const [message, setMessage] = useState("");


    async function loadKeywords() {

        const response = await api.get("/keywords");

        setKeywords(response.data);
    }


    useEffect(() => {
        loadKeywords();
    }, []);


    async function submitKeyword(event) {

        event.preventDefault();

        try {

            await api.post("/keywords", {
                word,
                definition,
                category
            });

            setMessage("Keyword submitted successfully.");

            setWord("");
            setDefinition("");
            setCategory("");

            loadKeywords();

        } catch (error) {

            setMessage(
                error.response?.data?.detail ||
                "Unable to submit keyword"
            );
        }
    }


    async function decideKeyword(id, decision) {

        const comment = prompt("Enter a comment (optional):") || "";

        await api.patch(
            `/keywords/${id}/decision`,
            {
                decision,
                comment
            }
        );

        loadKeywords();
    }


    return (
        <main style={{ padding: "30px" }}>

            <h1>Keyword Collection</h1>

            <form onSubmit={submitKeyword}>

                <input
                    placeholder="Gojjam word"
                    value={word}
                    onChange={e => setWord(e.target.value)}
                    required
                />

                <input
                    placeholder="Definition"
                    value={definition}
                    onChange={e => setDefinition(e.target.value)}
                    required
                />

                <input
                    placeholder="Category"
                    value={category}
                    onChange={e => setCategory(e.target.value)}
                />

                <button type="submit">
                    Submit Keyword
                </button>

            </form>

            <p>{message}</p>

            <h2>Submitted Keywords</h2>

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

                            <td>{item.category}</td>

                            <td>{item.status}</td>

                            <td>

                                {item.status === "pending" && (
                                    <>
                                        <button
                                            onClick={() => decideKeyword(
                                                item._id,
                                                "approved"
                                            )}
                                        >
                                            Approve
                                        </button>

                                        <button
                                            onClick={() => decideKeyword(
                                                item._id,
                                                "rejected"
                                            )}
                                        >
                                            Reject
                                        </button>
                                    </>
                                )}

                            </td>

                        </tr>

                    ))}

                </tbody>

            </table>

        </main>
    );
}
