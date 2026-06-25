import { apiClient } from "./client";

const AGENT_ENDPOINT = {
  LEAVE_AGENT:     "/leave/ai-chat/",
  TIMESHEET_AGENT: "/attendance/ai-chat/",
  GHD_AGENT:       "/ghd/ai-chat/",
  DOCUMENTS_AGENT: "/documents/ai-chat/",
  LOCATION_AGENT:  "/location-access/ai-chat/",
};

export async function callAI(agentKey, payload) {
  const endpoint = AGENT_ENDPOINT[agentKey] || AGENT_ENDPOINT.LEAVE_AGENT;
  const res = await apiClient.post(endpoint, payload);
  return res.data;
}

/** Dedicated follow-up Q&A on an already-presented document (no re-routing). */
export async function askDocumentFollowup({ doc_type, question, year, month }) {
  const res = await apiClient.post("/documents/followup/", {
    doc_type, question, year, month,
  });
  return res.data;
}

export async function uploadFiles(files) {
  if (!files || files.length === 0) return { urls: [] };
  const fd = new FormData();
  for (const f of files) fd.append("file", f);
  const res = await apiClient.post("/uploads/file/", fd, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return res.data;
}
