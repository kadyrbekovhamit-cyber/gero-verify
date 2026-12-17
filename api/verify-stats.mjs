import {report} from '../lib/meter.mjs'
import {send} from '../lib/transport.mjs'
export default async function handler(req,res){
  if(req.method!=='GET')return send(res,405,{error:'GET required'})
  try{
    const data=await report()
    res.setHeader('Vercel-CDN-Cache-Control','public, s-maxage=30')
    send(res,200,data)
  }catch{send(res,503,{error:'Counters unavailable'})}
}
