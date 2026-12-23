import { useEffect, useState } from "react";

import api from "../api";


export default function Dashboard() {

    const [data, setData] = useState(null);
    const [error, setError] = useState("");


    useEffect(() => {

        api.get("/dashboard")
            .then(response => {
                setData(response.data);
            })
            .catch(() => {
                setError("Unable to load dashboard");
            });

    }, []);


    if (error) {
        return <p>{error}</p>;
    }

    if (!data) {
        return <p>Loading dashboard...</p>;
    }


    const cards = [
        ["Total Keywords", data.total_keywords],
        ["Approved Keywords", data.approved_keywords],
        ["Pending Keywords", data.pending_keywords],
        ["Total Manuscripts", data.total_manuscripts],
        ["Approved Manuscripts", data.approved_manuscripts],
        ["Pending Reviews", data.pending_reviews],
        ["Volumes", data.total_volumes]
    ];


    return (
        <main style={styles.container}>

            <h1>Dashboard</h1>

            <p>
                Welcome to the Encyclopedia of Gojjam management system.
            </p>

            <h3>Your role: {data.role}</h3>

            <div style={styles.grid}>

                {cards.map(([title, value]) => (

                    <div key={title} style={styles.card}>

                        <h3>{title}</h3>

                        <h2>{value}</h2>

                    </div>

                ))}

            </div>

        </main>
    );
}


const styles = {
    container: {
        padding: "30px"
    },

    grid: {
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
        gap: "20px",
        marginTop: "30px"
    },

    card: {
        padding: "20px",
        background: "#ffffff",
        borderRadius: "8px",
        boxShadow: "0 2px 8px #ddd"
    }
};
