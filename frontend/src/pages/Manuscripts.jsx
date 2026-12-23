import { useEffect, useState } from "react";

import api from "../api";


export default function Manuscripts() {

    const [manuscripts, setManuscripts] = useState([]);

    const [keywordId, setKeywordId] = useState("");
    const [title, setTitle] = useState("");
    const [abstract, setAbstract] = useState("");
    const [content, setContent] = useState("");

    const [message, setMessage] = useState("");


    async function loadManuscripts() {

        const response = await api.get("/manuscripts");

        setManuscripts(response.data);
    }


    useEffect(() => {
        loadManuscripts();
    }, []);


    async function submitManuscript(event) {

        event.preventDefault();

        try {

            await api.post("/manuscripts", {
                keyword_id: keywordId,
                title,
                abstract,
                content
            });

            setMessage("Manuscript submitted successfully.");

            setKeywordId("");
            setTitle("");
            setAbstract("");
            setContent("");

            loadManuscripts();

        } catch (error) {

            setMessage(
                error.response?.data?.detail ||
                "Unable to submit manuscript"
            );
        }
    }


    return (
        <main style={{ padding: "30px" }}>

            <h1>Manuscript Management</h1>

            <h2>Submit Manuscript</h2>

            <form onSubmit={submitManuscript}>

                <input
                    placeholder="Approved Keyword ID"
                    value={keywordId}
                    onChange={e => setKeywordId(e.target.value)}
                    required
                />

                <input
                    placeholder="Manuscript Title"
                    value={title}
                    onChange={e => setTitle(e.target.value)}
                    required
                />

                <textarea
                    placeholder="Abstract"
                    value={abstract}
                    onChange={e => setAbstract(e.target.value)}
                    required
                />

                <textarea
                    placeholder="Manuscript Content"
                    value={content}
                    onChange={e => setContent(e.target.value)}
                    required
                    rows="10"
                />

                <button type="submit">
                    Submit Manuscript
                </button>

            </form>

            <p>{message}</p>

            <h2>Manuscripts</h2>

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

        </main>
    );
}
