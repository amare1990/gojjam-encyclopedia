import { useState } from "react";

import { useDispatch, useSelector } from "react-redux";

import { Link, useNavigate } from "react-router-dom";

import { registerUser } from "../features/authSlice";


export default function Register() {

    const [fullName, setFullName] = useState("");
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [affiliation, setAffiliation] = useState("");

    const dispatch = useDispatch();
    const navigate = useNavigate();

    const { loading, error } = useSelector(
        (state) => state.auth
    );


    async function handleSubmit(event) {

        event.preventDefault();

        const result = await dispatch(
            registerUser({
                full_name: fullName,
                email,
                password,
                affiliation: affiliation || null
            })
        );

        if (registerUser.fulfilled.match(result)) {
            navigate("/login", {
                state: {
                    message: "Registration successful. Please log in."
                }
            });
        }
    }


    return (

        <div style={styles.container}>

            <form
                onSubmit={handleSubmit}
                style={styles.form}
            >

                <h2>Encyclopedia of Gojjam</h2>

                <p>Create your account</p>


                <input
                    type="text"
                    placeholder="Full name"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    minLength={2}
                    maxLength={100}
                    required
                />


                <input
                    type="email"
                    placeholder="Email address"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                />


                <input
                    type="password"
                    placeholder="Password (minimum 8 characters)"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    minLength={8}
                    maxLength={128}
                    required
                />


                <input
                    type="text"
                    placeholder="Affiliation (optional)"
                    value={affiliation}
                    onChange={(e) => setAffiliation(e.target.value)}
                    maxLength={200}
                />


                {error && (
                    <p style={styles.error}>
                        {error}
                    </p>
                )}


                <button
                    type="submit"
                    disabled={loading}
                >
                    {loading ? "Creating account..." : "Register"}
                </button>


                <p>
                    Already have an account?{" "}
                    <Link to="/login">
                        Login here
                    </Link>
                </p>

            </form>

        </div>
    );
}


const styles = {

    container: {
        minHeight: "100vh",
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        background: "#f2f5f3"
    },

    form: {
        display: "flex",
        flexDirection: "column",
        gap: "15px",
        width: "350px",
        padding: "30px",
        background: "white",
        borderRadius: "10px",
        boxShadow: "0 2px 10px #ccc"
    },

    error: {
        color: "red",
        fontSize: "14px"
    }
};
