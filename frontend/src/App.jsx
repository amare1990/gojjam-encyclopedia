import { Routes, Route, Navigate } from "react-router-dom";
import { useSelector } from "react-redux";

import Navbar from "./components/Navbar";

import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import Keywords from "./pages/Keywords";
import Manuscripts from "./pages/Manuscripts";


function ProtectedLayout({ children }) {
    const token = useSelector(state => state.auth.token);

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
