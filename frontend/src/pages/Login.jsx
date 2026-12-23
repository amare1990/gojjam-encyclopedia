import { useState } from "react";

import { useDispatch, useSelector } from "react-redux";

import { Link, useLocation, useNavigate } from "react-router-dom";

import { loginUser } from "../features/authSlice";


export default function Login() {

    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");

    const dispatch = useDispatch();
    const navigate = useNavigate();
    const location = useLocation();

    const { loading, error } = useSelector(
        (state) => state.auth
    );


    async function handleSubmit(event) {

        event.preventDefault();

        const result = await dispatch(
            loginUser({ email, password })
        );

        if (loginUser.fulfilled.match(result)) {
            navigate("/");
        }
    }


    return (

        <div style={styles.container}>

            <form
                onSubmit={handleSubmit}
                style={styles.form}
            >

                <h2>Encyclopedia of Gojjam</h2>

                <p>Sign in to your account</p>


                {location.state?.message && (
                    <p style={styles.success}>
                        {location.state.message}
                    </p>
                )}


                <input
                    type="email"
                    placeholder="Email address"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                />


                <input
                    type="password"
                    placeholder="Password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    required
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
                    {loading ? "Signing in..." : "Login"}
                </button>


                <p>
                    Don't have an account?{" "}
                    <Link to="/register">
                        Register here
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
    },

    success: {
        color: "green",
        fontSize: "14px"
    }
};
