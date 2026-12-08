import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'
type Point = Record<string, unknown>
export default function EnergyChart({data}:{data:Point[]}) { return <ResponsiveContainer width="100%" height={300}><AreaChart data={data}><XAxis dataKey="date" hide/><YAxis/><Tooltip/><Area type="monotone" dataKey="kwh" stroke="#8bd6a1" fill="#234838"/></AreaChart></ResponsiveContainer> }
