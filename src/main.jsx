import React, {useEffect, useRef, useState} from 'react'
import {createRoot} from 'react-dom/client'
import {CircleHelp, X} from 'lucide-react'
import Nearby from './Nearby'
import './style.css'

function time(value) {
  return new Date(value).toLocaleTimeString('en-US', {timeZone:'Asia/Kolkata', hour:'numeric', minute:'2-digit'})
}
function age(m) {
  if (m == null) return 'Unavailable'
  if (!m) return 'Just now'
  if (m < 60) return m+' min ago'
  return Math.floor(m/60)+'h '+m%60+'m ago'
}
const reading = n => n == null ? '—' : +n.toFixed(2)
const unit = 'µg/m³'

function Modal({title, close, children}) {
  const ref = useRef(null)
  useEffect(()=>{ ref.current.showModal() }, [])
  return <dialog aria-label={title} ref={ref} onClose={close} onClick={e=>{if(e.target===ref.current)close()}}>
    <article><div className="row"><h2>{title}</h2><button className="icon" onClick={close} aria-label="Close"><X/></button></div>{children}</article>
  </dialog>
}

function Help({close}) {
  return <Modal title="How it works" close={close}>
    <h3>Nearby grounds</h3>
    <p>Choose your location to search mapped venues in India. We check up to eight nearby places, prioritising cricket grounds. Verify access, permission and pitch conditions with the venue.</p>
    <p>We withhold a recommendation during indicated fog or adverse weather, visibility below 2 km, modelled US AQI above 100, PM2.5 above 35 or PM10 above 100 µg/m³. Missing weather, incomplete regional data, no reliable PM2.5 monitor or unconfirmed cricket use also rule out a pick.</p>
    <p>These are conservative app filters, not official safety thresholds. US AQI 51–100 may still affect unusually sensitive people. See <a href="https://www.airnow.gov/aqi/aqi-basics/" target="_blank" rel="noreferrer">AirNow guidance</a>. US AQI differs from Indian AQI.</p>
    <p>Among eligible grounds, we prefer lower AQI and PM2.5 in bands of five, then visibility of at least 5 km, then shorter distance. Nearby grounds may share the same regional estimate or monitor.</p>
    <h3>Your location and distance</h3>
    <p>Search for a place, enter coordinates, choose Use my location or select Pin start and tap the map. A marks your location. B marks the selected ground. Distances are straight-line estimates. Road distances can be longer.</p>
    <p>The app uses your starting point to find grounds. OpenStreetMap services receive the approximate search area, Photon receives place searches, and OpenAQ and Open-Meteo receive venue coordinates.</p>
    <h3>Station readings</h3>
    <p>We choose a fixed monitor based on distance and freshness. Each contributes up to 50 points. A pick requires a reading within 10 km, less than four hours old and scoring at least 60 out of 100.</p>
    <p>Readings come from <a href="https://docs.openaq.org/" target="_blank" rel="noreferrer">OpenAQ</a>. We recheck conditions every five minutes while the page is visible. Check local advisories and conditions before practice.</p>
  </Modal>
}

function Detail({g,close}) {
  const fields = [['Station',g.station],['Provider',g.provider],['Ground to monitor',g.distance!=null && g.distance+' km'],
    ['Measured',g.timestamp && new Date(g.timestamp).toLocaleString('en-IN',{timeZone:'Asia/Kolkata'})+' IST'],
    ['PM2.5',g.pm25!=null && reading(g.pm25)+' '+unit],['PM10',g.pm10!=null ? reading(g.pm10)+' '+unit : 'Unavailable'],
    ['Confidence',g.confidence!=null && g.confidence+'/100']]
  return <Modal title={g.name} close={close}>
    <p>{g.reason || 'Latest station reading · '+age(g.age)}</p>
    {g.station && <dl>{fields.filter(([,value])=>value).map(([label,value])=><div className="row" key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl>}
    <p>Measurements are taken at the monitor. Conditions on the ground can differ.</p>
  </Modal>
}

function App(){
  const [modal,setModal]=useState(null)
  const close=()=>setModal(null)
  return <>
    <header><div className="wrap row">
      <div className="brand"><img src="/wind.svg" alt=""/>Clear Air Window</div>
      <button className="help" aria-label="How it works" onClick={()=>setModal('help')}><CircleHelp size={18}/><span>How it works</span></button>
    </div></header>
    <main className="wrap">
      <h1 className="heading">Find a cricket ground</h1>
      <Nearby details={setModal} time={time}/>
    </main>
    {modal==='help' ? <Help close={close}/> : modal && <Detail g={modal} close={close}/>}
  </>
}

createRoot(document.getElementById('root')).render(<App/>)
