import React, { useState } from 'react'
import { API_BASE } from './api'

export default function App(){
  const [destination, setDestination] = useState('Jaipur')
  const [startDate, setStartDate] = useState('2025-12-01')
  const [endDate, setEndDate] = useState('2025-12-05')
  const [interests, setInterests] = useState(['heritage','food'])
  const [budget, setBudget] = useState('moderate')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [data, setData] = useState(null)

  const interestOptions = ['heritage','food','adventure','nightlife','nature']

  async function generate(e){
    e.preventDefault()
    setLoading(true); setError(''); setData(null)
    try{
      const resp = await fetch(`${API_BASE}/api/generate_itinerary`, {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({
          destination,
          start_date: startDate,
          end_date: endDate,
          interests,
          budget
        })
      })
      if(!resp.ok){
        const t = await resp.text()
        throw new Error(t || ('Request failed: ' + resp.status))
      }
      const json = await resp.json()
      setData(json)
    }catch(err){
      setError(err.message || 'Something went wrong')
    }finally{
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <div className="header">
        <span className="badge">YatraSage AI</span>
        <h1>Personalized Trip Planner</h1>
      </div>

      <div className="card">
        <h2>Plan your trip</h2>
        <form onSubmit={generate}>
          <label>Destination</label>
          <input value={destination} onChange={e=>setDestination(e.target.value)} placeholder="e.g. Jaipur" required />

          <div className="row">
            <div>
              <label>Start date</label>
              <input type="date" value={startDate} onChange={e=>setStartDate(e.target.value)} required />
            </div>
            <div>
              <label>End date</label>
              <input type="date" value={endDate} onChange={e=>setEndDate(e.target.value)} required />
            </div>
          </div>

          <div className="row">
            <div>
              <label>Interests</label>
              <div>
                {interestOptions.map(opt => (
                  <label key={opt} className="small" style={{display:'inline-block',marginRight:12}}>
                    <input
                      type="checkbox"
                      checked={interests.includes(opt)}
                      onChange={(e)=>{
                        if(e.target.checked) setInterests(prev=>[...prev, opt])
                        else setInterests(prev=>prev.filter(x=>x!==opt))
                      }}
                    /> {' '}{opt}
                  </label>
                ))}
              </div>
            </div>
            <div>
              <label>Budget</label>
              <select value={budget} onChange={e=>setBudget(e.target.value)}>
                <option value="shoestring">shoestring</option>
                <option value="economy">economy</option>
                <option value="moderate">moderate</option>
                <option value="premium">premium</option>
                <option value="luxury">luxury</option>
              </select>
            </div>
          </div>

          <div style={{marginTop:12}}>
            <button className="button" disabled={loading}>{loading ? 'Generating...' : 'Generate Itinerary'}</button>
          </div>
        </form>
        {error && <p style={{color:'#dc2626', marginTop:8}}>{error}</p>}
        <p className="small" style={{marginTop:8}}>API base = {API_BASE}</p>
      </div>

      {data && (
        <div className="card">
          <h2>Itinerary for {data.destination}</h2>
          <p className="small">{data.notes}</p>
          <div>
            {data.days.map(d => (
              <div key={d.day} className="day">
                <strong>Day {d.day} • {d.date}</strong>
                <div style={{marginTop:6}}>
                  <em>{d.summary}</em>
                  <ul>
                    {d.activities.map((a,i)=>(<li key={i}>{a}</li>))}
                  </ul>
                </div>
              </div>
            ))}
          </div>
          <div className="links">
            {data.booking_links?.flights && <a href={data.booking_links.flights} target="_blank" rel="noreferrer">Book Flights on EMT</a>}
            {data.booking_links?.hotels && <a href={data.booking_links.hotels} target="_blank" rel="noreferrer">Book Hotels on EMT</a>}
            {data.booking_links?.activities && <a href={data.booking_links.activities} target="_blank" rel="noreferrer">Book Activities on EMT</a>}
          </div>
        </div>
      )}

      <div className="footer">
        Built for the Gen AI Hackathon • React + FastAPI • EMT redirects
      </div>
    </div>
  )
}
