import { Routes, Route, Navigate } from "react-router-dom";
import { useDispatch, useSelector } from "react-redux";

import { useEffect } from "react";

import { fetchCurrentUser } from "./features/authSlice";

import Navbar from "./components/Navbar";

import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import Keywords from "./pages/Keywords";
import Manuscripts from "./pages/Manuscripts";


function ProtectedLayout({ children }) {
    const { token, authChecked } = useSelector(
        state => state.auth
    );

    if (token && !authChecked) {
        return <p>Restoring your session...</p>;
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
                path="/login"
                element={<Login />}
            />

            <Route
                path="/register"
                element={<Register />}
            />

            <Route
                path="/"
                element={<Navigate to="/dashboard" replace />}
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
        </Routes>
    );
}
