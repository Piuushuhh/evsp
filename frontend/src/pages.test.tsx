// @vitest-environment jsdom
import React from 'react'
import { afterEach, expect, test, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { App } from './main'

afterEach(()=>{cleanup();vi.unstubAllGlobals()})
const dashboard={total_kwh:123,average_daily_kwh:12,occupied_breakdown_kwh:{},daily:[],buildings:[]}
test.each([['/','Energy intelligence'],['/explorer','Energy explorer'],['/alerts','Alert center'],['/recommendations','Recommendations'],['/impact','Impact report']])('renders %s from backend responses',async(path,title)=>{
 vi.stubGlobal('ResizeObserver',class{observe(){} unobserve(){} disconnect(){}})
 vi.stubGlobal('fetch',vi.fn(async(url:string)=>({ok:true,json:async()=>url.includes('dashboard')?dashboard:url.includes('impact')?{emission_factor:{kg_per_kwh:.727,source:'CEA',fiscal_year:'2023-24'},reports:[]}:[]})))
 render(<MemoryRouter initialEntries={[path]}><App/></MemoryRouter>)
 expect(await screen.findByRole('heading',{name:title})).toBeTruthy()
 if(path==='/recommendations')expect(await screen.findByRole('heading',{name:'Intervention history'})).toBeTruthy()
 if(path==='/impact')expect(await screen.findByText(/No completed interventions/)).toBeTruthy()
})

test('CSV upload shows progress and summary',async()=>{
 let finish:(value:unknown)=>void=()=>{}
 const pending=new Promise(resolve=>{finish=resolve})
 const fetchMock=vi.fn(async(url:string,options?:RequestInit)=>options?.method==='POST'?pending:{ok:true,json:async()=>url.includes('dashboard')?dashboard:[]})
 vi.stubGlobal('fetch',fetchMock)
 render(<MemoryRouter initialEntries={['/explorer']}><App/></MemoryRouter>)
 const file=new File(['timestamp,power\n1577836800,1000\n1577836860,1000'],'energy.csv',{type:'text/csv'})
 fireEvent.change(screen.getByLabelText('CSV file'),{target:{files:[file]}})
 fireEvent.change(screen.getByPlaceholderText('Building name'),{target:{value:'Library'}})
 fireEvent.submit(screen.getByRole('button',{name:'Validate and import'}).closest('form')!)
 expect(screen.getByRole('button',{name:/Importing/})).toBeTruthy()
 finish({ok:true,json:async()=>({rows:2,valid_hourly_rows:1,warnings:{duplicate_timestamps:0}})})
 expect(await screen.findByText(/Imported 2 rows into 1 hourly records/)).toBeTruthy()
 expect(fetchMock).toHaveBeenCalledWith('/api/uploads',expect.objectContaining({method:'POST'}))
})

test.each([['empty.csv','','CSV file is empty.'],['wrong.txt','x','Select a CSV file.']])('rejects invalid local upload %s',async(name,contents,message)=>{
 vi.stubGlobal('fetch',vi.fn(async()=>({ok:true,json:async()=>[]})))
 render(<MemoryRouter initialEntries={['/explorer']}><App/></MemoryRouter>)
 fireEvent.change(screen.getByLabelText('CSV file'),{target:{files:[new File([contents],name)]}})
 fireEvent.change(screen.getByPlaceholderText('Building name'),{target:{value:'Library'}})
 fireEvent.submit(screen.getByRole('button',{name:'Validate and import'}).closest('form')!)
 expect(await screen.findByText(message)).toBeTruthy()
})

test.each([['malformed.csv',{ok:false,text:async()=> 'Invalid CSV'},/Import failed: Invalid CSV/],['network.csv',null,/Network error during import/]])('reports upload failure %s',async(name,response,message)=>{
 vi.stubGlobal('fetch',vi.fn(async(url:string,options?:RequestInit)=>options?.method==='POST'?(response||Promise.reject(new Error('offline'))):{ok:true,json:async()=>url.includes('dashboard')?dashboard:[]}))
 render(<MemoryRouter initialEntries={['/explorer']}><App/></MemoryRouter>)
 fireEvent.change(screen.getByLabelText('CSV file'),{target:{files:[new File(['bad'],name)]}})
 fireEvent.change(screen.getByPlaceholderText('Building name'),{target:{value:'Library'}})
 fireEvent.submit(screen.getByRole('button',{name:'Validate and import'}).closest('form')!)
 expect(await screen.findByText(message)).toBeTruthy()
})

test('building and date controls request filtered dashboard',async()=>{
 const fetchMock=vi.fn(async(url:string)=>({ok:true,json:async()=>url.includes('buildings')?[{building:'Library'}]:dashboard}))
 vi.stubGlobal('fetch',fetchMock)
 render(<MemoryRouter initialEntries={['/explorer']}><App/></MemoryRouter>)
 await screen.findByRole('option',{name:'Library'})
 fireEvent.change(screen.getByLabelText('Building filter'),{target:{value:'Library'}})
 fireEvent.change(screen.getByLabelText('Start date'),{target:{value:'2016-01-01'}})
 await waitFor(()=>expect(fetchMock.mock.calls.some(([url])=>url.includes('building=Library')&&url.includes('start=2016-01-01'))).toBe(true))
})

test('alert filter requests building-specific alerts',async()=>{
 const fetchMock=vi.fn(async(url:string)=>({ok:true,json:async()=>url.includes('anomalies')?[]:[]}));vi.stubGlobal('fetch',fetchMock)
 render(<MemoryRouter initialEntries={['/alerts']}><App/></MemoryRouter>)
 fireEvent.change(await screen.findByLabelText('Filter alerts by building'),{target:{value:'Library'}})
 await waitFor(()=>expect(fetchMock.mock.calls.some(([url])=>url.includes('anomalies?building=Library'))).toBe(true))
})

test('intervention status and action are submitted',async()=>{
 const fetchMock=vi.fn(async(url:string,options?:RequestInit)=>({ok:true,json:async()=>options?.method==='POST'?{id:1}:url.includes('recommendations')?[{building:'Library',recommendation:'Review schedule',alert_count:2,potential_kwh:3}]:[]}))
 vi.stubGlobal('fetch',fetchMock)
 render(<MemoryRouter initialEntries={['/recommendations']}><App/></MemoryRouter>)
 fireEvent.change(await screen.findByLabelText('Intervention status'),{target:{value:'In progress'}})
 fireEvent.change(screen.getByPlaceholderText('Action taken or planned'),{target:{value:'Inspect timer'}})
 fireEvent.click(screen.getByRole('button',{name:'Record intervention'}))
 await screen.findByText('Action saved')
 const call=fetchMock.mock.calls.find(([,options])=>options?.method==='POST')
 expect(JSON.parse(String(call?.[1]?.body)).status).toBe('In progress')
})

test('impact report shows estimated values and source',async()=>{
 vi.stubGlobal('fetch',vi.fn(async()=>({ok:true,json:async()=>({emission_factor:{kg_per_kwh:.727,source:'CEA v21.0',fiscal_year:'2023-24'},reports:[{building:'Library',baseline_kwh:10,actual_kwh:8,saved_kwh:2,co2_kg:1.454,comparable_hours:4}]})})))
 render(<MemoryRouter initialEntries={['/impact']}><App/></MemoryRouter>)
 expect(await screen.findByText('2.0 kWh')).toBeTruthy()
 expect(screen.getByText(/CEA v21.0/)).toBeTruthy()
})

test('changes an existing intervention status',async()=>{
 const fetchMock=vi.fn(async(url:string,options?:RequestInit)=>({ok:true,json:async()=>options?.method==='PATCH'?{id:4,status:'Completed'}:url.includes('recommendations')?[]:url.includes('interventions')?[{id:4,building:'Library',action:'Inspect timer',status:'Proposed'}]:[]}))
 vi.stubGlobal('fetch',fetchMock)
 render(<MemoryRouter initialEntries={['/recommendations']}><App/></MemoryRouter>)
 fireEvent.change(await screen.findByLabelText('Status for intervention 4'),{target:{value:'Completed'}})
 await waitFor(()=>expect(fetchMock.mock.calls.some(([url,options])=>url==='/api/interventions/4'&&options?.method==='PATCH')).toBe(true))
})
