import { get, post } from './apiClient'

export const telemetryService = {
  readings: (params) => get('/telemetry', { params }),
  sensorReadings: (id, params) => get(`/sensors/${id}/readings`, { params }),
  uploadManualCsv: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return post('/ingestion/manual-csv', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}
