import { useEffect, useRef, useState } from "react";
import { useDispatch, useSelector } from "react-redux";

import api from "../api";
import {
    updateUserProfile,
    changeUserPassword,
    uploadProfilePicture,
    deleteProfilePicture
} from "../features/authSlice";

export default function Profile() {
    const dispatch = useDispatch();
    const user = useSelector(state => state.auth.user);
    const pictureVersion = useSelector(
        state => state.auth.profilePictureVersion
    );

    const fileInputRef = useRef(null);

    const [formData, setFormData] = useState({
        full_name: "",
        affiliation: ""
    });

    const [saving, setSaving] = useState(false);
    const [success, setSuccess] = useState("");
    const [error, setError] = useState("");

    const [pictureUrl, setPictureUrl] = useState("");
    const [pictureLoading, setPictureLoading] = useState(true);
    const [uploadingPicture, setUploadingPicture] = useState(false);
    const [removingPicture, setRemovingPicture] = useState(false);
    const [pictureSuccess, setPictureSuccess] = useState("");
    const [pictureError, setPictureError] = useState("");

    const [passwordData, setPasswordData] = useState({
        current_password: "",
        new_password: "",
        confirm_password: ""
    });

    const [changingPassword, setChangingPassword] = useState(false);
    const [passwordSuccess, setPasswordSuccess] = useState("");
    const [passwordError, setPasswordError] = useState("");
    const [showPasswords, setShowPasswords] = useState(false);

    useEffect(() => {
        if (user) {
            setFormData({
                full_name: user.full_name || "",
                affiliation: user.affiliation || ""
            });
        }
    }, [user]);

    // Load the authenticated user's private profile picture.
    useEffect(() => {
        let active = true;
        let objectUrl = null;

        async function loadPicture() {
            setPictureLoading(true);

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
            } finally {
                if (active) {
                    setPictureLoading(false);
                }
            }
        }

        if (user) {
            loadPicture();
        }

        return () => {
            active = false;
            if (objectUrl) {
                URL.revokeObjectURL(objectUrl);
            }
        };
    }, [user, pictureVersion]);

    function getInitials(name) {
        return (name || "User")
            .trim()
            .split(/\s+/)
            .slice(0, 2)
            .map(part => part.charAt(0).toUpperCase())
            .join("") || "U";
    }

    function handleChange(event) {
        const { name, value } = event.target;

        setFormData(previous => ({
            ...previous,
            [name]: value
        }));

        setSuccess("");
        setError("");
    }

    async function handleSubmit(event) {
        event.preventDefault();
        setSuccess("");
        setError("");

        const profileData = {
            full_name: formData.full_name.trim(),
            affiliation: formData.affiliation.trim() || null
        };

        if (profileData.full_name.length < 2) {
            setError("Full name must contain at least 2 characters.");
            return;
        }

        try {
            setSaving(true);
            await dispatch(updateUserProfile(profileData)).unwrap();
            setSuccess("Your profile has been updated successfully.");
        } catch (requestError) {
            setError(
                typeof requestError === "string"
                    ? requestError
                    : "Unable to update your profile."
            );
        } finally {
            setSaving(false);
        }
    }

    async function handlePictureSelection(event) {
        const picture = event.target.files?.[0];

        // Allow selecting the same file again later.
        event.target.value = "";

        if (!picture) return;

        setPictureSuccess("");
        setPictureError("");

        const allowedTypes = [
            "image/jpeg",
            "image/png",
            "image/webp"
        ];

        if (!allowedTypes.includes(picture.type)) {
            setPictureError("Please select a JPEG, PNG, or WebP image.");
            return;
        }

        if (picture.size > 2 * 1024 * 1024) {
            setPictureError("The image must not exceed 2 MB.");
            return;
        }

        try {
            setUploadingPicture(true);

            await dispatch(uploadProfilePicture(picture)).unwrap();

            setPictureSuccess("Profile picture uploaded successfully.");
        } catch (requestError) {
            setPictureError(
                typeof requestError === "string"
                    ? requestError
                    : "Unable to upload profile picture."
            );
        } finally {
            setUploadingPicture(false);
        }
    }

    async function handleRemovePicture() {
        if (!window.confirm("Are you sure you want to remove your profile picture?")) {
            return;
        }

        setPictureSuccess("");
        setPictureError("");

        try {
            setRemovingPicture(true);

            await dispatch(deleteProfilePicture()).unwrap();

            setPictureSuccess("Profile picture removed successfully.");
        } catch (requestError) {
            setPictureError(
                typeof requestError === "string"
                    ? requestError
                    : "Unable to remove profile picture."
            );
        } finally {
            setRemovingPicture(false);
        }
    }

    function handlePasswordChange(event) {
        const { name, value } = event.target;

        setPasswordData(previous => ({
            ...previous,
            [name]: value
        }));

        setPasswordSuccess("");
        setPasswordError("");
    }

    async function handlePasswordSubmit(event) {
        event.preventDefault();
        setPasswordSuccess("");
        setPasswordError("");

        if (passwordData.new_password.length < 8) {
            setPasswordError(
                "New password must contain at least 8 characters."
            );
            return;
        }

        if (
            passwordData.new_password !== passwordData.confirm_password
        ) {
            setPasswordError("New passwords do not match.");
            return;
        }

        if (
            passwordData.current_password === passwordData.new_password
        ) {
            setPasswordError(
                "New password must be different from the current password."
            );
            return;
        }

        try {
            setChangingPassword(true);

            await dispatch(
                changeUserPassword({
                    current_password: passwordData.current_password,
                    new_password: passwordData.new_password
                })
            ).unwrap();

            setPasswordSuccess(
                "Your password has been changed successfully."
            );

            setPasswordData({
                current_password: "",
                new_password: "",
                confirm_password: ""
            });
        } catch (requestError) {
            setPasswordError(
                typeof requestError === "string"
                    ? requestError
                    : "Unable to change your password."
            );
        } finally {
            setChangingPassword(false);
        }
    }

    if (!user) {
        return (
            <main style={styles.container}>
                <p>Loading profile...</p>
            </main>
        );
    }

    const initials = getInitials(user.full_name);

    return (
        <main style={styles.container}>
            {/* PROFILE CARD */}
            <section style={styles.card}>
                <div style={styles.heading}>
                    <span style={styles.eyebrow}>ACCOUNT MANAGEMENT</span>
                    <h1 style={styles.title}>My Profile</h1>
                    <p style={styles.description}>
                        View and update your personal and institutional
                        information.
                    </p>
                </div>

                <div style={styles.identity}>
                    <div style={styles.avatar}>
                        {pictureUrl ? (
                            <img
                                src={pictureUrl}
                                alt={`${user.full_name}'s profile`}
                                style={styles.avatarImage}
                            />
                        ) : (
                            initials
                        )}
                    </div>

                    <div>
                        <h2 style={styles.name}>{user.full_name}</h2>
                        <p style={styles.role}>
                            {(user.role || "").replaceAll("_", " ")}
                        </p>
                    </div>
                </div>

                {/* PROFILE PICTURE MANAGEMENT */}
                <div style={styles.pictureSection}>
                    <h3 style={styles.sectionTitle}>Profile Picture</h3>

                    <p style={styles.description}>
                        Upload a JPEG, PNG, or WebP image. Maximum size: 2 MB.
                    </p>

                    {pictureSuccess && (
                        <div style={styles.successMessage} role="status">
                            {pictureSuccess}
                        </div>
                    )}

                    {pictureError && (
                        <div style={styles.errorMessage} role="alert">
                            {pictureError}
                        </div>
                    )}

                    <div style={styles.pictureActions}>
                        <button
                            type="button"
                            onClick={() => fileInputRef.current?.click()}
                            disabled={uploadingPicture || removingPicture}
                            style={styles.secondaryButton}
                        >
                            {uploadingPicture
                                ? "Uploading..."
                                : pictureUrl
                                    ? "Replace Picture"
                                    : "Upload Picture"}
                        </button>

                        {pictureUrl && (
                            <button
                                type="button"
                                onClick={handleRemovePicture}
                                disabled={uploadingPicture || removingPicture}
                                style={styles.removeButton}
                            >
                                {removingPicture
                                    ? "Removing..."
                                    : "Remove Picture"}
                            </button>
                        )}

                        {pictureLoading && (
                            <span style={styles.loadingText}>
                                Loading picture...
                            </span>
                        )}
                    </div>

                    <input
                        ref={fileInputRef}
                        type="file"
                        accept="image/jpeg,image/png,image/webp"
                        onChange={handlePictureSelection}
                        style={{ display: "none" }}
                    />
                </div>

                {success && (
                    <div style={styles.successMessage} role="status">
                        {success}
                    </div>
                )}

                {error && (
                    <div style={styles.errorMessage} role="alert">
                        {error}
                    </div>
                )}

                <form onSubmit={handleSubmit}>
                    <div style={styles.field}>
                        <label htmlFor="full_name" style={styles.label}>
                            Full name
                        </label>

                        <input
                            id="full_name"
                            name="full_name"
                            type="text"
                            value={formData.full_name}
                            onChange={handleChange}
                            minLength={2}
                            maxLength={100}
                            required
                            style={styles.input}
                        />
                    </div>

                    <div style={styles.field}>
                        <label htmlFor="email" style={styles.label}>
                            Registered email address
                        </label>

                        <input
                            id="email"
                            type="email"
                            value={user.email}
                            readOnly
                            disabled
                            style={styles.disabledInput}
                        />

                        <small style={styles.helpText}>
                            Email addresses cannot be changed after registration.
                            Contact an administrator if a correction is required.
                        </small>
                    </div>

                    <div style={styles.field}>
                        <label htmlFor="affiliation" style={styles.label}>
                            Institutional affiliation
                        </label>

                        <input
                            id="affiliation"
                            name="affiliation"
                            type="text"
                            value={formData.affiliation}
                            onChange={handleChange}
                            maxLength={200}
                            placeholder="University, organization, or institution"
                            style={styles.input}
                        />
                    </div>

                    <div style={styles.actions}>
                        <button
                            type="submit"
                            disabled={saving}
                            style={styles.saveButton}
                        >
                            {saving ? "Saving changes..." : "Save Changes"}
                        </button>
                    </div>
                </form>
            </section>

            {/* CHANGE PASSWORD CARD */}
            <section style={styles.card}>
                <div style={styles.heading}>
                    <span style={styles.eyebrow}>ACCOUNT SECURITY</span>
                    <h2 style={styles.title}>Change Password</h2>
                    <p style={styles.description}>
                        Update your account password to keep your account secure.
                    </p>
                </div>

                {passwordSuccess && (
                    <div style={styles.successMessage} role="status">
                        {passwordSuccess}
                    </div>
                )}

                {passwordError && (
                    <div style={styles.errorMessage} role="alert">
                        {passwordError}
                    </div>
                )}

                <form onSubmit={handlePasswordSubmit}>
                    {[
                        {
                            id: "current_password",
                            label: "Current password",
                            autoComplete: "current-password"
                        },
                        {
                            id: "new_password",
                            label: "New password",
                            autoComplete: "new-password"
                        },
                        {
                            id: "confirm_password",
                            label: "Confirm new password",
                            autoComplete: "new-password"
                        }
                    ].map(field => (
                        <div style={styles.field} key={field.id}>
                            <label htmlFor={field.id} style={styles.label}>
                                {field.label}
                            </label>

                            <input
                                id={field.id}
                                name={field.id}
                                type={showPasswords ? "text" : "password"}
                                value={passwordData[field.id]}
                                onChange={handlePasswordChange}
                                minLength={
                                    field.id === "current_password"
                                        ? undefined
                                        : 8
                                }
                                maxLength={128}
                                autoComplete={field.autoComplete}
                                required
                                style={styles.input}
                            />
                        </div>
                    ))}

                    <label style={styles.showPassword}>
                        <input
                            type="checkbox"
                            checked={showPasswords}
                            onChange={event =>
                                setShowPasswords(event.target.checked)
                            }
                        />
                        Show passwords
                    </label>

                    <p style={styles.passwordHint}>
                        Your new password must contain at least 8 characters.
                    </p>

                    <div style={styles.actions}>
                        <button
                            type="submit"
                            disabled={changingPassword}
                            style={styles.saveButton}
                        >
                            {changingPassword
                                ? "Changing password..."
                                : "Change Password"}
                        </button>
                    </div>
                </form>
            </section>
        </main>
    );
}

const styles = {
    container: {
        maxWidth: "900px",
        margin: "0 auto",
        padding: "48px 24px",
        display: "flex",
        flexDirection: "column",
        gap: "28px"
    },
    card: {
        background: "#ffffff",
        border: "1px solid #e8e3d8",
        borderRadius: "12px",
        padding: "36px",
        boxShadow: "0 4px 18px rgba(25, 35, 55, 0.06)"
    },
    heading: {
        marginBottom: "30px"
    },
    eyebrow: {
        color: "#a17b36",
        fontSize: "12px",
        fontWeight: "700",
        letterSpacing: "1.5px"
    },
    title: {
        color: "#17243a",
        fontSize: "32px",
        margin: "10px 0"
    },
    description: {
        color: "#6b7280",
        lineHeight: 1.6
    },
    identity: {
        display: "flex",
        alignItems: "center",
        gap: "16px",
        padding: "20px 0",
        marginBottom: "28px",
        borderTop: "1px solid #eeeae2",
        borderBottom: "1px solid #eeeae2"
    },
    avatar: {
        width: "60px",
        height: "60px",
        borderRadius: "50%",
        background: "#17243a",
        color: "#ffffff",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        fontSize: "20px",
        fontWeight: "700",
        flexShrink: 0,
        overflow: "hidden"
    },
    avatarImage: {
        width: "100%",
        height: "100%",
        objectFit: "cover"
    },
    name: {
        color: "#17243a",
        fontSize: "18px",
        margin: "0 0 6px"
    },
    role: {
        color: "#a17b36",
        fontSize: "13px",
        textTransform: "capitalize",
        margin: 0
    },
    pictureSection: {
        padding: "0 0 26px",
        marginBottom: "26px",
        borderBottom: "1px solid #eeeae2"
    },
    sectionTitle: {
        color: "#17243a",
        fontSize: "18px",
        marginBottom: "8px"
    },
    pictureActions: {
        display: "flex",
        alignItems: "center",
        flexWrap: "wrap",
        gap: "12px",
        marginTop: "16px"
    },
    secondaryButton: {
        background: "#17243a",
        color: "#ffffff",
        border: "none",
        borderRadius: "6px",
        padding: "11px 18px",
        fontSize: "14px",
        fontWeight: "600",
        cursor: "pointer"
    },
    removeButton: {
        background: "#fff0f0",
        color: "#a52a2a",
        border: "1px solid #f0cccc",
        borderRadius: "6px",
        padding: "11px 18px",
        fontSize: "14px",
        fontWeight: "600",
        cursor: "pointer"
    },
    loadingText: {
        color: "#6b7280",
        fontSize: "13px"
    },
    field: {
        display: "flex",
        flexDirection: "column",
        gap: "8px",
        marginBottom: "22px"
    },
    actions: {
        marginTop: "30px"
    },
    saveButton: {
        background: "#17243a",
        color: "#ffffff",
        border: "none",
        borderRadius: "6px",
        padding: "13px 24px",
        fontSize: "14px",
        fontWeight: "600",
        cursor: "pointer"
    },
    successMessage: {
        background: "#edf8f0",
        color: "#246b3b",
        border: "1px solid #c8e8d0",
        borderRadius: "6px",
        padding: "12px 16px",
        marginBottom: "22px"
    },
    errorMessage: {
        background: "#fff0f0",
        color: "#a52a2a",
        border: "1px solid #f0cccc",
        borderRadius: "6px",
        padding: "12px 16px",
        marginBottom: "22px"
    },
    label: {
        color: "#17243a",
        fontSize: "14px",
        fontWeight: "600"
    },
    input: {
        width: "100%",
        boxSizing: "border-box",
        padding: "12px 14px",
        border: "1px solid #d8d4ca",
        borderRadius: "6px",
        fontSize: "14px",
        outlineColor: "#a17b36",
        background: "#ffffff"
    },
    disabledInput: {
        width: "100%",
        boxSizing: "border-box",
        padding: "12px 14px",
        border: "1px solid #d8d4ca",
        borderRadius: "6px",
        fontSize: "14px",
        background: "#f3f4f6",
        color: "#6b7280",
        cursor: "not-allowed"
    },
    helpText: {
        color: "#6b7280"
    },
    showPassword: {
        display: "flex",
        alignItems: "center",
        gap: "8px",
        color: "#4b5563",
        fontSize: "14px",
        cursor: "pointer"
    },
    passwordHint: {
        color: "#6b7280",
        fontSize: "13px",
        marginTop: "12px"
    }
};
