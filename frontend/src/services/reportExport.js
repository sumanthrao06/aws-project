const esc = (value) => String(value ?? '—').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c])
const safe = (value) => String(value ?? '').normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/₂/g, '2').replace(/₂/g, '2').replace(/[^\x20-\x7e]/g, '-').trim()
const fmt = (value) => Number.isFinite(Number(value)) ? Number(value).toLocaleString('en-US', { maximumFractionDigits: 1 }) : String(value ?? '—')

function reportSections(report) {
  const { metrics: m, buildings = [], alerts = [], sensors = [], readings = [], manualReadings = [], quality = {} } = report
  const sourceRows = buildings.map((b) => { const records = [...readings.filter((r) => String(r.buildingId) === String(b.id)), ...manualReadings.filter((r) => String(r.buildingId) === String(b.id))]; const count = (type) => records.filter((r) => r.sourceType === type).length; const total = records.length || 1; return [b.name, `${fmt(count('AUTOMATED') * 100 / total)}%`, `${fmt(count('MANUAL') * 100 / total)}%`, `${fmt(count('ESTIMATED') * 100 / total)}%`, `${fmt(count('SIMULATED') * 100 / total)}%`, fmt(quality.offlineSensors)] })
  const failures = sensors.filter((s) => ['Offline','Warning','Malfunctioning','Under Maintenance'].includes(s.status) || (s.calibrationDueAt && Date.parse(s.calibrationDueAt) < Date.now())).map((s) => [s.id, s.room, s.status, s.lastCommunicationAt ? new Date(s.lastCommunicationAt).toLocaleString() : 'Unknown', s.healthReason || 'Calibration or maintenance review required'])
  return [
    { title: 'Campus snapshot', columns: ['Measure', 'Current value', 'Measure', 'Current value'], rows: [
      ['Buildings', fmt(m.buildings), 'Floors', fmt(m.floors)], ['Rooms', fmt(m.rooms), 'Active sensors', fmt(m.activeSensors)], ['Offline sensors', fmt(m.offlineSensors), 'Open alerts', fmt(m.openAlerts)], ['Energy in sample data', `${fmt(m.energyKwh)} kWh`, 'Mean indoor temperature', `${fmt(m.temperatureC)} °C`], ['Mean CO2', `${fmt(m.co2Ppm)} ppm`, 'Aggregated occupancy', fmt(m.occupancy)], ['Mean building score', `${fmt(m.efficiency)} / 100`, 'Generated', new Date(report.generatedAt).toLocaleString()],
    ] },
    { title: 'Building performance', columns: ['Building', 'Category', 'Floors', 'Rooms', 'Energy (kWh)', 'Sensors', 'Score', 'Status'], rows: buildings.map((b) => [b.name, b.type, b.floors, b.rooms, fmt(b.energy), b.sensors, `${fmt(b.score)} / 100`, b.status]) },
    { title: 'Data quality and source distribution', columns: ['Indicator', 'Value', 'Indicator', 'Value'], rows: [['Data quality score', `${fmt(quality.score)} / 100`, 'Missing data proxy', `${fmt(quality.missingDataPercent)}%`], ['Automated readings', `${fmt(quality.sourcePercent?.AUTOMATED)}%`, 'Manual readings', `${fmt(quality.sourcePercent?.MANUAL)}%`], ['Estimated readings', `${fmt(quality.sourcePercent?.ESTIMATED)}%`, 'Simulated readings', `${fmt(quality.sourcePercent?.SIMULATED)}%`], ['Offline sensors', fmt(quality.offlineSensors), 'Unverified manual readings', fmt(quality.unverifiedReadings)], ['Invalid readings rejected', fmt(quality.invalidReadings), 'Duplicate readings rejected', fmt(quality.duplicateReadings)]] },
    { title: 'Building source breakdown', columns: ['Building', 'Automated', 'Manual', 'Estimated', 'Simulated', 'Offline sensors'], rows: sourceRows },
    { title: 'Sensor failures and calibration', columns: ['Sensor', 'Room', 'Status', 'Last communication', 'Reason'], rows: failures },
    { title: 'Alert history', columns: ['Severity', 'Alert', 'Location', 'Status', 'Detected', 'Value / threshold'], rows: alerts.map((a) => [a.severity, a.title, a.location, a.status || 'New', a.detectedAt ? new Date(a.detectedAt).toLocaleString() : a.when, `${fmt(a.detectedValue)} / ${fmt(a.threshold)}`]) },
    { title: 'Sensor inventory', columns: ['Sensor ID', 'Type', 'Location', 'Latest reading', 'Status', 'Updated'], rows: sensors.map((s) => [s.id, s.type, s.room, s.reading, s.status, s.updated]) },
    { title: 'Manual reading and verification history', columns: ['Recorded', 'Location', 'Metric', 'Value', 'Uploaded by', 'Verification'], rows: manualReadings.map((r) => [new Date(r.recordedAt).toLocaleString(), r.roomId, r.metricType, `${fmt(r.value)} ${r.unit}`, r.uploadedBy, `${r.verificationStatus}${r.verifiedBy ? ` by ${r.verifiedBy}` : ''}`]) },
    { title: 'Recent telemetry', columns: ['Timestamp', 'Sensor', 'Building', 'Stream', 'Value', 'Unit', 'Source'], rows: readings.slice(-40).reverse().map((r) => [new Date(r.recordedAt || r.timestamp).toLocaleString(), r.sensorId, r.buildingId, r.type, fmt(r.value), r.unit, r.sourceType || 'SIMULATED']) },
  ]
}

function wordHtml(report) {
  const sections = reportSections(report)
  const table = ({ title, columns, rows }) => `<h2>${esc(title)}</h2><table><thead><tr>${columns.map((c) => `<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>${rows.length ? rows.map((row) => `<tr>${row.map((cell) => `<td>${esc(cell)}</td>`).join('')}</tr>`).join('') : `<tr><td colspan="${columns.length}">No records available</td></tr>`}</tbody></table>`
  const disclosure = report.manualReadings?.length ? 'DATA QUALITY NOTICE: This report contains manually entered readings because certain sensors were unavailable during the reporting period. These values may not accurately represent actual environmental or energy conditions and have not necessarily been independently verified.' : 'No manual readings are included in this report.'
  const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><title>Smart Campus Facility Report</title><style>@page{size:landscape;margin:0.55in}body{font-family:Arial,sans-serif;color:#202124;font-size:10pt}h1{font-size:23pt;margin:0 0 5pt;color:#202a38}h2{font-size:14pt;margin:22pt 0 8pt;color:#24354b;border-bottom:1px solid #cfd5dc;padding-bottom:5pt}.subtitle{color:#5f6368;margin-bottom:15pt}.note{background:#f4f5f6;border-left:3px solid #68798e;padding:8pt 10pt;margin:12pt 0}table{border-collapse:collapse;width:100%;margin:0 0 14pt;table-layout:auto}thead{display:table-header-group}tr{page-break-inside:avoid}th{background:#283748;color:#fff;font-weight:bold;text-align:left}th,td{border:1px solid #d7d9dc;padding:6pt 7pt;vertical-align:top}tbody tr:nth-child(even){background:#f3f5f7}td{overflow-wrap:anywhere}.footer{color:#68717c;font-size:8pt;margin-top:20pt}</style></head><body><h1>Smart Campus Facility Report</h1><div class="subtitle">Campus operations summary | Generated ${esc(new Date(report.generatedAt).toLocaleString())}</div><div class="note">${esc(disclosure)}<br/>Energy sample period is unspecified. Source types are shown separately. Occupancy is an aggregate count with no individual identity data.</div>${sections.map(table).join('')}<div class="footer">CC0406 Smart-Campus Telemetry Federation &amp; Facility Efficiency Analytics</div></body></html>`
  return html
}

function pdfDocument(report) {
  const pages = [[]]
  let y = 548
  const page = () => { pages.push([]); y = 548 }
  const cmd = (s) => pages[pages.length - 1].push(s)
  const text = (value, x, yy, size = 9, color = '0.13 0.15 0.18') => { const str = safe(value).replaceAll('\\', '\\\\').replaceAll('(', '\\(').replaceAll(')', '\\)'); cmd(`BT /F1 ${size} Tf ${color} rg 1 0 0 1 ${x.toFixed(1)} ${yy.toFixed(1)} Tm (${str}) Tj ET`) }
  const line = (x1, yy, x2, color = '0.82 0.84 0.86') => cmd(`${color} RG 0.6 w ${x1} ${yy} m ${x2} ${yy} l S`)
  const title = () => { text('SMART CAMPUS FACILITY REPORT', 42, y, 18, '0.12 0.17 0.23'); y -= 25; text(`CC0406  |  Generated ${new Date(report.generatedAt).toLocaleString()}`, 42, y, 9, '0.37 0.40 0.44'); y -= 19 }
  title()
  const disclosure = report.manualReadings?.length ? 'DATA QUALITY NOTICE: This report contains manually entered readings because certain sensors were unavailable during the reporting period. These values may not accurately represent actual environmental or energy conditions and have not necessarily been independently verified.' : 'No manual readings are included. Energy sample period is unspecified. Occupancy is aggregated.'
  const noticeLines = disclosure.match(/.{1,145}(?:\s|$)/g) || [disclosure]; noticeLines.forEach((line, i) => text(line.trim(), 42, y - i * 11, 8, '0.37 0.40 0.44')); y -= noticeLines.length * 11 + 12
  const drawTable = (section) => {
    if (y < 80) { page(); title() }
    text(section.title.toUpperCase(), 42, y, 12, '0.15 0.22 0.30'); y -= 17
    const widths = section.columns.length <= 4 ? Array(section.columns.length).fill(758 / section.columns.length) : Array(section.columns.length).fill(758 / section.columns.length)
    const rowDraw = (row, header = false) => {
      const cells = row.map((v) => safe(v)); const heights = cells.map((v, i) => Math.max(1, Math.ceil(v.length / Math.max(8, Math.floor(widths[i] / 5.2))))); const h = Math.max(22, Math.max(...heights) * 11 + 8)
      if (y - h < 45) { page(); title(); text(`${section.title.toUpperCase()} (CONTINUED)`, 42, y, 12, '0.15 0.22 0.30'); y -= 17; rowDraw(section.columns, true) }
      const bottom = y - h
      if (header) cmd(`0.16 0.22 0.29 rg 42 ${bottom} 758 ${h} re f`)
      else if (Math.floor(y / h) % 2 === 0) cmd(`0.95 0.96 0.97 rg 42 ${bottom} 758 ${h} re f`)
      let x = 45
      cells.forEach((value, i) => { const chars = Math.max(8, Math.floor((widths[i] - 7) / 5.2)); const chunks = value.match(new RegExp(`.{1,${chars}}`, 'g')) || ['']; chunks.slice(0, Math.max(1, Math.floor((h - 5) / 10))).forEach((chunk, j) => text(chunk, x, y - 13 - j * 10, header ? 7.2 : 7.3, header ? '1 1 1' : '0.16 0.18 0.20')); x += widths[i] })
      line(42, bottom, 800); y = bottom
    }
    rowDraw(section.columns, true); section.rows.forEach((r) => rowDraw(r)); y -= 16
  }
  reportSections(report).forEach(drawTable)
  const objects = []; const add = (s) => (objects.push(s), objects.length)
  const catalogId = add(''); const pagesId = add(''); const fontId = add('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>'); const pageIds = []
  pages.forEach((commands) => { const stream = commands.join('\n'); const streamId = add(`<< /Length ${stream.length} >>\nstream\n${stream}\nendstream`); const id = add(`<< /Type /Page /Parent ${pagesId} 0 R /MediaBox [0 0 842 595] /Resources << /Font << /F1 ${fontId} 0 R >> >> /Contents ${streamId} 0 R >>`); pageIds.push(`${id} 0 R`) })
  objects[pagesId - 1] = `<< /Type /Pages /Kids [${pageIds.join(' ')}] /Count ${pageIds.length} >>`; objects[catalogId - 1] = `<< /Type /Catalog /Pages ${pagesId} 0 R >>`
  let output = '%PDF-1.4\n%CampusReport\n'; const offsets = [0]
  objects.forEach((object, i) => { offsets.push(output.length); output += `${i + 1} 0 obj\n${object}\nendobj\n` })
  const xref = output.length; output += `xref\n0 ${objects.length + 1}\n0000000000 65535 f \n`; offsets.slice(1).forEach((offset) => { output += `${String(offset).padStart(10, '0')} 00000 n \n` }); output += `trailer\n<< /Size ${objects.length + 1} /Root ${catalogId} 0 R >>\nstartxref\n${xref}\n%%EOF`
  return output
}

export function downloadReport(report, format) {
  const stamp = new Date(report.generatedAt).toISOString().slice(0, 10)
  if (format === 'pdf') {
    const blob = new Blob([pdfDocument(report)], { type: 'application/pdf' }); const url = URL.createObjectURL(blob); const a = document.createElement('a'); a.href = url; a.download = `campus-facility-report-${stamp}.pdf`; a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000)
  } else if (format === 'doc') {
    const blob = new Blob(['\ufeff', wordHtml(report)], { type: 'application/msword' }); const url = URL.createObjectURL(blob); const a = document.createElement('a'); a.href = url; a.download = `campus-facility-report-${stamp}.doc`; a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000)
  } else throw new Error('Choose PDF or Word format')
}
