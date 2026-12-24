import React, { useEffect, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { detect } from './api'
import './style.css'

const formats = { image: '.jpg,.jpeg,.png', video: '.mp4' }
const number = new Intl.NumberFormat('vi-VN', { maximumFractionDigits: 2 })
const limits = import.meta.env.VITE_LIMIT_PROFILE === 'render-free'
  ? { uploadMiB: 4, imagePixels: 1500000, videoPixels: 307200, videoSeconds: 3, videoFrames: 36 }
  : { uploadMiB: 8, imagePixels: 4000000, videoPixels: 921600, videoSeconds: 5, videoFrames: 150 }
const percent = value => `${number.format(value * 100)}%`

function useObjectUrl(blob) {
  const [url, setUrl] = useState('')
  useEffect(() => {
    if (!blob) {
      setUrl('')
      return
    }
    const next = URL.createObjectURL(blob)
    setUrl(next)
    return () => URL.revokeObjectURL(next)
  }, [blob])
  return url
}

function Media({ mode, url, label }) {
  const [failed, setFailed] = useState(false)
  if (failed) return <p className="media-note">Trình duyệt không mở được tệp này.</p>
  return mode === 'image'
    ? <img src={url} alt={label} onError={() => setFailed(true)} />
    : <video src={url} aria-label={label} controls playsInline preload="metadata"
        onError={() => setFailed(true)} />
}

function Results({ mode, result, busy }) {
  const url = useObjectUrl(result?.blob)
  return (
    <section className="panel results" aria-labelledby="result-heading" aria-busy={busy}>
      <header className="panel-head">
        <h2 id="result-heading">Kết quả nhận diện</h2>
        {result && url && <a className="download" href={url}
          download={mode === 'image' ? 'yolo-ket-qua.jpg' : 'yolo-ket-qua.mp4'}>↓ Tải kết quả</a>}
      </header>
      <div className="viewer">
        {busy ? <div className="placeholder" role="status"><span className="spinner" />
          <strong>Đang nhận diện…</strong><span>YOLO đang phân tích tệp của bạn.</span></div>
          : result && url ? <Media key={url} mode={mode} url={url} label="Kết quả có khung nhận diện" />
          : <div className="placeholder"><span className="target" aria-hidden="true">⌖</span>
            <strong>Chưa có kết quả</strong><span>Chọn tệp và bấm Bắt đầu nhận diện.</span></div>}
      </div>
      {result && <div className="details" aria-live="polite">
        <dl className="metrics">
          <div><dt>{mode === 'image' ? 'Phát hiện' : 'Lượt phát hiện'}</dt><dd>{result.count}</dd></div>
          <div><dt>Thời gian xử lý</dt><dd>{number.format(result.processing_ms)} ms</dd></div>
          {mode === 'video' && <>
            <div><dt>Khung hình</dt><dd>{result.frames}</dd></div>
            <div><dt>Tốc độ</dt><dd>{number.format(result.fps)} FPS</dd></div>
            <div><dt>Thời lượng</dt><dd>{number.format(result.duration_seconds)} giây</dd></div>
          </>}
        </dl>
        <h3>Số lượng theo lớp</h3>
        {result.count ? <ul className="counts">
          {Object.entries(result.counts).map(([label, count]) =>
            <li key={label}><span>{label}</span><strong>{count}</strong></li>)}
        </ul> : <p>Không có phát hiện đạt ngưỡng đã chọn.</p>}
        {mode === 'video' && <p className="hint">Số lượt được cộng qua các khung hình. Một đối tượng có thể được đếm nhiều lần.</p>}
        {result.detections?.length > 0 && <>
          <h3>Chi tiết phát hiện</h3>
          <div className="table-wrap" tabIndex="0" aria-label="Bảng chi tiết phát hiện">
            <table><thead><tr><th scope="col">Lớp</th><th scope="col">Độ tin cậy</th>
              <th scope="col">Khung [x1, y1, x2, y2] (px)</th></tr></thead>
              <tbody>{result.detections.map((item, index) => <tr key={index}>
                <td>{item.label}</td><td>{percent(item.confidence)}</td>
                <td>{item.bbox_xyxy.map(value => number.format(value)).join(' · ')}</td>
              </tr>)}</tbody>
            </table>
          </div>
        </>}
      </div>}
    </section>
  )
}

function App() {
  const [mode, setMode] = useState('image')
  const [file, setFile] = useState(null)
  const [confidence, setConfidence] = useState('0.25')
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const input = useRef(null)
  const request = useRef(null)
  const preview = useObjectUrl(file)

  useEffect(() => () => request.current?.abort(), [])

  function selectMode(next) {
    if (mode === next) return
    setMode(next)
    setFile(null)
    setResult(null)
    setError('')
    input.current.value = ''
  }

  function selectFile(event) {
    const candidate = event.target.files[0]
    setFile(null)
    setResult(null)
    setError('')
    if (!candidate) return
    const extension = candidate.name.slice(candidate.name.lastIndexOf('.')).toLowerCase()
    if (!formats[mode].split(',').includes(extension) || !candidate.size ||
        candidate.size > limits.uploadMiB * 1024 * 1024) {
      setError(`Hãy chọn tệp đúng định dạng, có nội dung và không quá ${limits.uploadMiB} MiB.`)
      event.target.value = ''
      return
    }
    setFile(candidate)
  }

  async function submit(event) {
    event.preventDefault()
    if (!file || request.current) return
    const controller = new AbortController()
    request.current = controller
    setError('')
    setResult(null)
    setBusy(true)
    try {
      setResult(await detect(mode, file, confidence, controller.signal))
    } catch (failure) {
      if (failure.name !== 'AbortError') setError(failure.message)
    } finally {
      request.current = null
      setBusy(false)
    }
  }

  return <>
    <header className="top">
      <div className="shell top-inner">
        <div className="brand"><span aria-hidden="true">⌖</span> YOLO Lab</div>
        <div className="model">YOLO11n <span>·</span> CPU</div>
      </div>
    </header>
    <main className="shell">
      <div className="intro">
        <h1>Nhận diện đối tượng</h1>
        <p>Phân tích ảnh hoặc video ngắn, xem khung nhận diện và tải kết quả.</p>
      </div>
      <div className="workspace">
        <section className="panel controls" aria-labelledby="upload-heading">
          <header className="panel-head"><h2 id="upload-heading">Tệp đầu vào</h2></header>
          <form onSubmit={submit}>
            <fieldset disabled={busy}>
              <legend>Chế độ</legend>
              <div className="switch">
                <button type="button" aria-pressed={mode === 'image'} onClick={() => selectMode('image')}>Ảnh</button>
                <button type="button" aria-pressed={mode === 'video'} onClick={() => selectMode('video')}>Video</button>
              </div>
              <label className="file-picker">
                <span className="picker-icon" aria-hidden="true">↑</span>
                <strong>{file ? 'Đổi tệp' : 'Chọn tệp'}</strong>
                <span className="filename">{file?.name || (mode === 'image' ? 'JPG, JPEG, PNG' : 'MP4')}</span>
                <input ref={input} type="file" accept={formats[mode]} onChange={selectFile}
                  aria-label="Chọn tệp đầu vào" />
              </label>
              <p className="hint limit">Tối đa {limits.uploadMiB} MiB · {mode === 'image'
                ? `${number.format(limits.imagePixels)} pixel`
                : `${limits.videoSeconds} giây · ${limits.videoFrames} khung · ${number.format(limits.videoPixels)} pixel/khung`}</p>
              {file && preview && <div className="preview">
                <span>Xem trước</span><Media key={preview} mode={mode} url={preview} label="Xem trước tệp đầu vào" />
              </div>}
              <div className="threshold">
                <label htmlFor="confidence">Ngưỡng tin cậy</label>
                <output htmlFor="confidence">{percent(Number(confidence))}</output>
                <input id="confidence" type="range" min="0" max="1" step="0.01"
                  value={confidence} onChange={event => setConfidence(event.target.value)} />
                <div className="range-labels"><span>0%</span><span>100%</span></div>
              </div>
              <button className="submit" disabled={!file || busy}>
                {busy ? 'Đang xử lý…' : 'Bắt đầu nhận diện'}
              </button>
            </fieldset>
            {error && <p className="error" role="alert">{error}</p>}
          </form>
        </section>
        <Results mode={mode} result={result} busy={busy} />
      </div>
    </main>
    <footer className="shell">Vũ Phú Anh Tuấn · 20233703 <span>Mini Project Mạng máy tính</span></footer>
  </>
}

createRoot(document.getElementById('root')).render(<App />)

