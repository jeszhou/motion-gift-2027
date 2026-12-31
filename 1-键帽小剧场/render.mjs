import {spawnSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
const args=process.argv.slice(2)
if(args[0]?.endsWith('stage.html'))args.shift()
const main=fileURLToPath(new URL('./起步/出片.py',import.meta.url))
const r=spawnSync('/usr/bin/python3',['-B',main,...args],{stdio:'inherit'})
if(r.error) throw r.error
process.exitCode=r.status??1
