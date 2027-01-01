import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import api from "../api";

export const registerUser = createAsyncThunk(
    "auth/register",
    async (userData, thunkAPI) => {
        try {
            const response = await api.post("/auth/register", userData);
            return response.data;
        } catch (error) {
            return thunkAPI.rejectWithValue(
                error.response?.data?.detail || "Registration failed"
            );
        }
    }
);

export const loginUser = createAsyncThunk(
    "auth/login",
    async (credentials, thunkAPI) => {
        try {
            const response = await api.post("/auth/login", credentials);
            localStorage.setItem("token", response.data.access_token);
            return response.data;
        } catch (error) {
            return thunkAPI.rejectWithValue(
                error.response?.data?.detail || "Login failed"
            );
        }
    }
);

export const fetchCurrentUser = createAsyncThunk(
    "auth/fetchCurrentUser",
    async (_, thunkAPI) => {
        try {
            const response = await api.get("/auth/me");
            return response.data;
        } catch (error) {
            localStorage.removeItem("token");
            return thunkAPI.rejectWithValue(
                error.response?.data?.detail || "Unable to restore session"
            );
        }
    }
);

export const updateUserProfile = createAsyncThunk(
    "auth/updateUserProfile",
    async (profileData, thunkAPI) => {
        try {
            const response = await api.put("/auth/me", profileData);
            return response.data;
        } catch (error) {
            return thunkAPI.rejectWithValue(
                error.response?.data?.detail || "Profile update failed"
            );
        }
    }
);

export const changeUserPassword = createAsyncThunk(
    "auth/changeUserPassword",
    async (passwordData, thunkAPI) => {
        try {
            const response = await api.put(
                "/auth/change-password",
                passwordData
            );
            return response.data;
        } catch (error) {
            return thunkAPI.rejectWithValue(
                error.response?.data?.detail || "Password change failed"
            );
        }
    }
);

export const uploadProfilePicture = createAsyncThunk(
    "auth/uploadProfilePicture",
    async (picture, thunkAPI) => {
        try {
            const formData = new FormData();
            formData.append("picture", picture);

            const response = await api.post(
                "/auth/me/profile-picture",
                formData,
                {
                    headers: {
                        "Content-Type": "multipart/form-data"
                    }
                }
            );

            return response.data;
        } catch (error) {
            return thunkAPI.rejectWithValue(
                error.response?.data?.detail ||
                "Profile picture upload failed"
            );
        }
    }
);

export const deleteProfilePicture = createAsyncThunk(
    "auth/deleteProfilePicture",
    async (_, thunkAPI) => {
        try {
            const response = await api.delete(
                "/auth/me/profile-picture"
            );
            return response.data;
        } catch (error) {
            return thunkAPI.rejectWithValue(
                error.response?.data?.detail ||
                "Profile picture removal failed"
            );
        }
    }
);

const authSlice = createSlice({
    name: "auth",

    initialState: {
        user: null,
        token: localStorage.getItem("token"),
        loading: false,
        authChecked: false,
        error: null,
        profilePictureVersion: 0
    },

    reducers: {
        logout: (state) => {
            state.user = null;
            state.token = null;
            state.authChecked = true;
            state.profilePictureVersion = 0;
            localStorage.removeItem("token");
        },

        clearAuthError: (state) => {
            state.error = null;
        }
    },

    extraReducers: (builder) => {
        builder
            .addCase(registerUser.pending, (state) => {
                state.loading = true;
                state.error = null;
            })
            .addCase(registerUser.fulfilled, (state) => {
                state.loading = false;
            })
            .addCase(registerUser.rejected, (state, action) => {
                state.loading = false;
                state.error = action.payload;
            })

            .addCase(loginUser.pending, (state) => {
                state.loading = true;
                state.error = null;
            })
            .addCase(loginUser.fulfilled, (state, action) => {
                state.loading = false;
                state.user = action.payload.user;
                state.token = action.payload.access_token;
                state.authChecked = true;
                state.profilePictureVersion = 0;
            })
            .addCase(loginUser.rejected, (state, action) => {
                state.loading = false;
                state.error = action.payload;
                state.authChecked = true;
            })

            .addCase(fetchCurrentUser.pending, (state) => {
                state.loading = true;
            })
            .addCase(fetchCurrentUser.fulfilled, (state, action) => {
                state.loading = false;
                state.user = action.payload;
                state.authChecked = true;
            })
            .addCase(fetchCurrentUser.rejected, (state) => {
                state.loading = false;
                state.user = null;
                state.token = null;
                state.authChecked = true;
            })

            .addCase(updateUserProfile.pending, (state) => {
                state.loading = true;
                state.error = null;
            })
            .addCase(updateUserProfile.fulfilled, (state, action) => {
                state.loading = false;
                state.user = action.payload;
            })
            .addCase(updateUserProfile.rejected, (state, action) => {
                state.loading = false;
                state.error = action.payload;
            })

            .addCase(uploadProfilePicture.fulfilled, (state) => {
                state.profilePictureVersion += 1;
            })
            .addCase(deleteProfilePicture.fulfilled, (state) => {
                state.profilePictureVersion += 1;
            });
    }
});

export const { logout, clearAuthError } = authSlice.actions;

export default authSlice.reducer;
