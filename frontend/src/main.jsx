import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'

createRoot(document.getElementById('root')).render(
  <div style={{
    height: "100vh",
    width: "100vw",
    overflow: "hidden",
    background: "#0A0E1A"
  }}>
    <App />
  </div>
)
