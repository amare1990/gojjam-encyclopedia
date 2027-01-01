import { useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { Link, useNavigate } from "react-router-dom";

import { registerUser } from "../features/authSlice";

export default function Register() {
    const [fullName, setFullName] = useState("");
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [confirmPassword, setConfirmPassword] = useState("");
    const [affiliation, setAffiliation] = useState("");

    const [showPassword, setShowPassword] = useState(false);
    const [showConfirmPassword, setShowConfirmPassword] = useState(false);
    const [validationError, setValidationError] = useState("");

    const dispatch = useDispatch();
    const navigate = useNavigate();

    const { loading, error } = useSelector(state => state.auth);

    async function handleSubmit(event) {
        event.preventDefault();
        setValidationError("");

        if (password !== confirmPassword) {
            setValidationError("Passwords do not match.");
            return;
        }

        if (password.length < 8) {
            setValidationError("Password must contain at least 8 characters.");
            return;
        }

        const result = await dispatch(
            registerUser({
                full_name: fullName.trim(),
                email: email.trim(),
                password,
                affiliation: affiliation.trim() || null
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
        <main className="auth-page">
            <section className="auth-card">
                <div className="auth-heading">
                    <span className="auth-symbol">ጎ</span>

                    <h1>Join Our Community</h1>

                    <p>
                        Create an account and contribute to preserving
                        the heritage and knowledge of Gojjam.
                    </p>
                </div>

                <form onSubmit={handleSubmit} className="auth-form">
                    <div className="auth-field">
                        <label htmlFor="fullName">Full Name</label>

                        <input
                            id="fullName"
                            type="text"
                            placeholder="Enter your full name"
                            value={fullName}
                            onChange={e => setFullName(e.target.value)}
                            minLength={2}
                            maxLength={100}
                            autoComplete="name"
                            required
                        />
                    </div>

                    <div className="auth-field">
                        <label htmlFor="email">Email Address</label>

                        <input
                            id="email"
                            type="email"
                            placeholder="Enter your email address"
                            value={email}
                            onChange={e => setEmail(e.target.value)}
                            autoComplete="email"
                            required
                        />
                    </div>

                    <div className="auth-field">
                        <label htmlFor="password">Password</label>

                        <div className="password-input-wrapper">
                            <input
                                id="password"
                                type={showPassword ? "text" : "password"}
                                placeholder="Minimum 8 characters"
                                value={password}
                                onChange={e => setPassword(e.target.value)}
                                minLength={8}
                                maxLength={128}
                                autoComplete="new-password"
                                required
                            />

                            <button
                                type="button"
                                className="password-toggle"
                                onClick={() => setShowPassword(value => !value)}
                                aria-label={
                                    showPassword ? "Hide password" : "Show password"
                                }
                            >
                                {showPassword ? "Hide" : "Show"}
                            </button>
                        </div>
                    </div>

                    <div className="auth-field">
                        <label htmlFor="confirmPassword">
                            Confirm Password
                        </label>

                        <div className="password-input-wrapper">
                            <input
                                id="confirmPassword"
                                type={showConfirmPassword ? "text" : "password"}
                                placeholder="Enter your password again"
                                value={confirmPassword}
                                onChange={e => {
                                    setConfirmPassword(e.target.value);
                                    setValidationError("");
                                }}
                                minLength={8}
                                maxLength={128}
                                autoComplete="new-password"
                                required
                            />

                            <button
                                type="button"
                                className="password-toggle"
                                onClick={() =>
                                    setShowConfirmPassword(value => !value)
                                }
                                aria-label={
                                    showConfirmPassword
                                        ? "Hide confirmation password"
                                        : "Show confirmation password"
                                }
                            >
                                {showConfirmPassword ? "Hide" : "Show"}
                            </button>
                        </div>

                        {confirmPassword && (
                            <small
                                className={
                                    password === confirmPassword
                                        ? "password-match"
                                        : "password-mismatch"
                                }
                            >
                                {password === confirmPassword
                                    ? "Passwords match"
                                    : "Passwords do not match"}
                            </small>
                        )}
                    </div>

                    <div className="auth-field">
                        <label htmlFor="affiliation">
                            Affiliation <span>(Optional)</span>
                        </label>

                        <input
                            id="affiliation"
                            type="text"
                            placeholder="University, organization, etc."
                            value={affiliation}
                            onChange={e => setAffiliation(e.target.value)}
                            maxLength={200}
                        />
                    </div>

                    {(validationError || error) && (
                        <div className="auth-error" role="alert">
                            {validationError || error}
                        </div>
                    )}

                    <button
                        type="submit"
                        className="auth-submit"
                        disabled={loading}
                    >
                        {loading ? "Creating Account..." : "Create Account"}
                    </button>
                </form>

                <div className="auth-footer">
                    Already have an account?{" "}
                    <Link to="/login">Sign In</Link>
                </div>

                <p className="auth-privacy-note">
                    Your information will be used to manage your
                    Encyclopedia of Gojjam account.
                </p>
            </section>
        </main>
    );
}