import { apiClient } from "./client";

export const authApi = {
  login: (emp_id, password) =>
    apiClient.post("/auth/login/", { emp_id, password }).then((r) => r.data),
  me: () => apiClient.get("/auth/me/").then((r) => r.data),
};

export const leaveApi = {
  balance: () => apiClient.get("/leave/balance/").then((r) => r.data),
  list:    () => apiClient.get("/leave/list/").then((r) => r.data),
  apply:   (payload) => apiClient.post("/leave/apply/", payload).then((r) => r.data),
  cancel:  (id) => apiClient.post(`/leave/cancel/${id}/`).then((r) => r.data),
};

export const timesheetApi = {
  getMonth: (year, month) =>
    apiClient.get(`/attendance/month/?year=${year}&month=${month}`).then((r) => r.data),
  allowed:  () => apiClient.get("/attendance/allowed-dates/").then((r) => r.data),
  fill:     (payload) => apiClient.post("/attendance/fill/", payload).then((r) => r.data),
};

export const ghdApi = {
  catalogues: () => apiClient.get("/ghd/catalogues/").then((r) => r.data),
  list:       () => apiClient.get("/ghd/requests/").then((r) => r.data),
  register:   (payload) =>
    apiClient.post("/ghd/requests/register/", payload).then((r) => r.data),
};

export const documentApi = {
  list:   (doc_type) =>
    apiClient
      .get("/documents/list/" + (doc_type ? `?doc_type=${doc_type}` : ""))
      .then((r) => r.data),
  years:  (doc_type) =>
    apiClient.get(`/documents/years/?doc_type=${doc_type}`).then((r) => r.data),
  months: (doc_type, year) =>
    apiClient.get(`/documents/months/?doc_type=${doc_type}&year=${year}`).then((r) => r.data),
  get:    (id) => apiClient.get(`/documents/view/${id}/`).then((r) => r.data),
};

export const locationApi = {
  locations: () => apiClient.get("/location-access/locations/").then((r) => r.data),
  list:      () => apiClient.get("/location-access/requests/").then((r) => r.data),
  create:    (payload) =>
    apiClient.post("/location-access/requests/create/", payload).then((r) => r.data),
  revoke:    (id) =>
    apiClient.post(`/location-access/requests/${id}/revoke/`).then((r) => r.data),
};

export const employeeApi = {
  profile: () => apiClient.get("/employees/profile/").then((r) => r.data),
  tasks:   () => apiClient.get("/employees/tasks/").then((r) => r.data),
};

export const ghdApi2 = {
  catalogues: () => apiClient.get("/ghd/catalogues/").then((r) => r.data),
  list:       () => apiClient.get("/ghd/requests/").then((r) => r.data),
  register:   (p) => apiClient.post("/ghd/requests/register/", p).then((r) => r.data),
};
