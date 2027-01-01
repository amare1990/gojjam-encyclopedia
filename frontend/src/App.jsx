import { Routes, Route, Navigate } from "react-router-dom";
import { useDispatch, useSelector } from "react-redux";
import { useEffect } from "react";

import { fetchCurrentUser } from "./features/authSlice";

import Navbar from "./components/Navbar";

import Home from "./pages/Home";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Profile from "./pages/Profile";
import Dashboard from "./pages/Dashboard";
import Keywords from "./pages/Keywords";
import Manuscripts from "./pages/Manuscripts";

function PublicLayout({ children }) {
    return (
        <>
            <Navbar />
            {children}
        </>
    );
}

function ProtectedLayout({ children }) {
    const { token, authChecked } = useSelector(
        state => state.auth
    );

    if (token && !authChecked) {
        return <p className="page-loading">Restoring your session...</p>;
    }

    if (!token) {
        return <Navigate to="/login" replace />;
    }

    return (
        <>
            <Navbar />
            {children}
        </>
    );
}

export default function App() {
    const dispatch = useDispatch();
    const token = useSelector(state => state.auth.token);

    useEffect(() => {
        if (token) {
            dispatch(fetchCurrentUser());
        }
    }, [dispatch, token]);

    return (
        <Routes>
            <Route
                path="/"
                element={
                    <PublicLayout>
                        <Home />
                    </PublicLayout>
                }
            />

            <Route
                path="/login"
                element={
                    <PublicLayout>
                        <Login />
                    </PublicLayout>
                }
            />

            <Route
                path="/register"
                element={
                    <PublicLayout>
                        <Register />
                    </PublicLayout>
                }
            />

            <Route
                path="/dashboard"
                element={
                    <ProtectedLayout>
                        <Dashboard />
                    </ProtectedLayout>
                }
            />

            <Route
                path="/profile"
                element={
                    <ProtectedLayout>
                        <Profile />
                    </ProtectedLayout>
                }
            />

            <Route
                path="/keywords"
                element={
                    <ProtectedLayout>
                        <Keywords />
                    </ProtectedLayout>
                }
            />

            <Route
                path="/manuscripts"
                element={
                    <ProtectedLayout>
                        <Manuscripts />
                    </ProtectedLayout>
                }
            />

            <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
    );
}