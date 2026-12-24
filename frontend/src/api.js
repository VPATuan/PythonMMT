const localBuild = import.meta.env.DEV || import.meta.env.MODE === 'local-web'
const apiBase = (import.meta.env.VITE_API_URL ??
  (localBuild ? 'http://localhost:8000' : '')).replace(/\/+$/, '')

export async function detect(mode, file, confidence, signal) {
  const body = new FormData()
  body.append('file', file)
  body.append('confidence', confidence)
  const response = await fetch(`${apiBase}/api/detect/${mode}`, {
    method: 'POST', body, signal,
  }).catch(error => {
    if (error.name === 'AbortError') throw error
    throw new Error('Không kết nối được API. Kiểm tra Backend và cấu hình CORS.')
  })
  const payload = await response.json().catch(() => null)
  if (!response.ok) {
    const detail = typeof payload?.detail === 'string' ? payload.detail : 'Yêu cầu không thành công.'
    throw new Error(`HTTP ${response.status} · ${detail}`)
  }
  const media = payload?.[mode]
  if (!media?.base64 || !media.mime_type) throw new Error('API trả dữ liệu kết quả không hợp lệ.')
  const bytes = Uint8Array.from(atob(media.base64), byte => byte.charCodeAt(0))
  delete payload[mode]
  return { ...payload, blob: new Blob([bytes], { type: media.mime_type }) }
}
