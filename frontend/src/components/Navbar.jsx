import { useEffect, useRef, useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { useDispatch, useSelector } from "react-redux";

import api from "../api";
import { logout } from "../features/authSlice";

export default function Navbar() {
    const dispatch = useDispatch();
    const navigate = useNavigate();

    const { token, user, profilePictureVersion } = useSelector(
        state => state.auth
    );

    const [menuOpen, setMenuOpen] = useState(false);
    const [pictureUrl, setPictureUrl] = useState("");
    const menuRef = useRef(null);

    const fullName = user?.full_name || "Account";
    const email = user?.email || "";
    const role = user?.role || "";

    const initials = fullName
        .trim()
        .split(/\s+/)
        .slice(0, 2)
        .map(part => part.charAt(0).toUpperCase())
        .join("") || "U";

    useEffect(() => {
        let active = true;
        let objectUrl = null;

        async function loadPicture() {
            try {
                const response = await api.get(
                    "/auth/me/profile-picture",
                    { responseType: "blob" }
                );

                objectUrl = URL.createObjectURL(response.data);

                if (active) {
                    setPictureUrl(objectUrl);
                } else {
                    URL.revokeObjectURL(objectUrl);
                }
            } catch {
                if (active) {
                    setPictureUrl("");
                }
            }
        }

        if (token && user) {
            loadPicture();
        } else {
            setPictureUrl("");
        }

        return () => {
            active = false;
            if (objectUrl) {
                URL.revokeObjectURL(objectUrl);
            }
        };
    }, [token, user, profilePictureVersion]);

    useEffect(() => {
        function handleOutsideClick(event) {
            if (
                menuRef.current &&
                !menuRef.current.contains(event.target)
            ) {
                setMenuOpen(false);
            }
        }

        function handleEscape(event) {
            if (event.key === "Escape") {
                setMenuOpen(false);
            }
        }

        document.addEventListener("mousedown", handleOutsideClick);
        document.addEventListener("keydown", handleEscape);

        return () => {
            document.removeEventListener("mousedown", handleOutsideClick);
            document.removeEventListener("keydown", handleEscape);
        };
    }, []);

    function handleLogout() {
        dispatch(logout());
        setMenuOpen(false);
        navigate("/", { replace: true });
    }

    function renderAvatar(className = "account-avatar") {
        return (
            <span className={className}>
                {pictureUrl ? (
                    <img
                        src={pictureUrl}
                        alt=""
                        className="account-avatar-image"
                    />
                ) : (
                    initials
                )}
            </span>
        );
    }

    return (
        <header className="site-header">
            <nav className="navbar">
                <Link to="/" className="brand">
                    <span className="brand-symbol">ጎ</span>

                    <span className="brand-text">
                        <strong>ENCYCLOPEDIA</strong>
                        <small>OF GOJJAM</small>
                    </span>
                </Link>

                <div className="nav-links">
                    <NavLink to="/" end>
                        Home
                    </NavLink>

                    <a href="/#about">About</a>
                    <a href="/#explore">Explore</a>

                    {token && (
                        <>
                            <NavLink to="/dashboard">Dashboard</NavLink>
                            <NavLink to="/keywords">Keywords</NavLink>
                            <NavLink to="/manuscripts">Manuscripts</NavLink>
                        </>
                    )}
                </div>

                {token && user ? (
                    <div className="account-menu" ref={menuRef}>
                        <button
                            type="button"
                            className="account-trigger"
                            onClick={() => setMenuOpen(open => !open)}
                            aria-expanded={menuOpen}
                            aria-haspopup="true"
                            aria-label="Open account menu"
                        >
                            {renderAvatar()}

                            <span className="account-trigger-name">
                                {fullName}
                            </span>

                            <span
                                className={`account-chevron ${
                                    menuOpen ? "open" : ""
                                }`}
                            >
                                ▾
                            </span>
                        </button>

                        {menuOpen && (
                            <div className="account-dropdown">
                                <div className="account-dropdown-header">
                                    {renderAvatar(
                                        "account-avatar account-avatar-large"
                                    )}

                                    <div className="account-identity">
                                        <strong>{fullName}</strong>
                                        <span>{email}</span>
                                        <small>
                                            {role.replaceAll("_", " ")}
                                        </small>
                                    </div>
                                </div>

                                <div className="account-dropdown-divider" />

                                <Link
                                    to="/dashboard"
                                    className="account-dropdown-link"
                                    onClick={() => setMenuOpen(false)}
                                >
                                    <span>▦</span>
                                    Dashboard
                                </Link>

                                <Link
                                    to="/profile"
                                    className="account-dropdown-link"
                                    onClick={() => setMenuOpen(false)}
                                >
                                    <span>◉</span>
                                    My Profile
                                </Link>

                                <div className="account-dropdown-divider" />

                                <button
                                    type="button"
                                    className="account-logout"
                                    onClick={handleLogout}
                                >
                                    <span>↪</span>
                                    Log Out
                                </button>
                            </div>
                        )}
                    </div>
                ) : (
                    <div className="nav-auth-actions">
                        <Link to="/login" className="nav-login">
                            Sign In
                        </Link>

                        <Link to="/register" className="nav-register">
                            Join Us
                        </Link>
                    </div>
                )}
            </nav>
        </header>
    );
}
