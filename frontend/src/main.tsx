import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './app/App'
import './i18n'
import './index.css'

// Sem menu de contexto do navegador nem zoom por Ctrl+roda: parece app, não página.
window.addEventListener('contextmenu', (event) => {
  if (!(event.target instanceof HTMLInputElement || event.target instanceof HTMLTextAreaElement)) event.preventDefault()
})
window.addEventListener('wheel', (event) => event.ctrlKey && event.preventDefault(), { passive: false })

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
