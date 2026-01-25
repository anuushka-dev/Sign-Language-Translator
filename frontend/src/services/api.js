// src/services/api.js
import axios from "axios";

const API_URL = "http://127.0.0.1:8000";

export const predictFrame = async (base64Image) => {
  const res = await axios.post(`${API_URL}/predict`, {
    image: base64Image,
  });

  if (!res.data || res.data.confidence === undefined) {
    throw new Error("Invalid response from backend");
  }

  return res.data; // { prediction, confidence }
};
