import { get } from './apiClient'
export const reportService = { list: (params) => get('/reports', { params }), download: (id) => get(`/reports/${id}/download`, { responseType: 'blob' }) }
