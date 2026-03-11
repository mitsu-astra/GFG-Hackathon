import axios from "axios";

const API = axios.create({ baseURL: "http://localhost:8000" });

export async function queryData(question, conversationHistory = []) {
  const { data } = await API.post("/api/query", {
    question,
    conversation_history: conversationHistory,
  });
  return data;
}

export async function uploadCSV(file) {
  const form = new FormData();
  form.append("file", file);
  const { data } = await API.post("/api/upload", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function getTables() {
  const { data } = await API.get("/api/tables");
  return data;
}

export async function getSchema() {
  const { data } = await API.get("/api/schema");
  return data;
}
