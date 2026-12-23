import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import api from "../api";


export const loginUser = createAsyncThunk(
    "auth/login",
    async (credentials, thunkAPI) => {
        try {
            const response = await api.post(
                "/auth/login",
                credentials
            );

            localStorage.setItem(
                "token",
                response.data.access_token
            );

            return response.data;

        } catch (error) {
            return thunkAPI.rejectWithValue(
                error.response?.data?.detail || "Login failed"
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
        error: null
    },

    reducers: {
        logout: (state) => {
            state.user = null;
            state.token = null;
            localStorage.removeItem("token");
        }
    },

    extraReducers: (builder) => {
        builder
            .addCase(loginUser.pending, (state) => {
                state.loading = true;
                state.error = null;
            })

            .addCase(loginUser.fulfilled, (state, action) => {
                state.loading = false;
                state.user = action.payload.user;
                state.token = action.payload.access_token;
            })

            .addCase(loginUser.rejected, (state, action) => {
                state.loading = false;
                state.error = action.payload;
            });
    }
});


export const { logout } = authSlice.actions;

export default authSlice.reducer;
