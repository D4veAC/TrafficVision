'use strict';
const $ = id => document.getElementById(id);
const source = $('source'), image = $('frame'), video = $('input-video'), canvas = $('capture');
let generation = 0, metrics = null, timer, paused, ended, cue, fileUrl, lastTime, actionSeq = 0;
const isDemo = () => source.value.startsWith('traffic_');
const sourceGroup = () => source.selectedOptions[0].parentElement.dataset;
const isNetwork = () => Boolean(sourceGroup().provider) || source.value === 'configured_cctv';
const isBrowser = () => ['local_video', 'browser_webcam'].includes(source.value);
async function api(path, body) {
    const res = await fetch('/api/' + path, body ? {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)} : {cache:'no-store'});
    const data = await res.json();
    if (!res.ok) throw Error(data.error || 'The request failed.');
    return data;
}
function note(s) {
    if ($('status').textContent === s) return;
    $('status').textContent = s;
    $('status').parentElement.dataset.state = /connected|playing/i.test(s) ? 'active' : /unavailable|stopped/i.test(s) ? 'error' : 'waiting';
}
function error(e) { $('message').textContent = e.message; }
function buttons(parent, objects, overlay, m) {
    const existing = new Map(Array.from(parent.children, b => [+b.dataset.id,b]));
    for (const {id,label,box:[x,y,w,h]} of objects) {
        let b = existing.get(id);
        if (!b) {
            b = document.createElement('button'); b.dataset.id = id; b.ariaLabel = 'Lock object ' + id;
            if (overlay) { b.className = 'hit'; b.tabIndex = -1; } else b.textContent = '#' + id;
            b.onclick = () => lock(id); parent.append(b);
        }
        const caption=(label ? label + " " : "") + "#" + id;
        if(!overlay && b.textContent!==caption) b.textContent=caption;
        b.ariaLabel="Lock "+caption;
        existing.delete(id);
        b.setAttribute('aria-pressed', String(id === m.target.id)); b.classList.toggle('selected', id === m.target.id);
        if (overlay) Object.assign(b.style,{left:100*x/m.width+'%',top:100*y/m.height+'%',width:100*w/m.width+'%',height:100*h/m.height+'%'});
    }
    for (const b of existing.values()) b.remove();
}
function render(m) {
    metrics = m;
    const t=m.target, label = {none:'No object selected', locked:`Following ${m.objects.find(o=>o.id===t.id)?.label || "object"} #${t.id}`, searching:`Looking for object #${t.id}`, lost:`Lost object #${t.id}`}[t.state];
    if ($('target-title').textContent !== label) $('target-title').textContent = label;
    $('target-speed').textContent = t.speed == null ? '\u2014' : `${t.speed.toFixed(1)} ${m.unit}`;
    $('target-crossed').textContent = t.id == null ? '\u2014' : t.crossed ? 'Crossed' : 'No crossing recorded';
    $('release').disabled = t.id == null; $('count').textContent = m.vehicle_count; $('visible').textContent = m.objects.length;
    $('target-title').closest('.target-box').dataset.state = t.state;
    $('target-hint').textContent = {none:'Select a box or an ID to follow it.',locked:'Following this object across frames.',searching:'Waiting for it to reappear.',lost:'Select a visible object to start again.'}[t.state];
    buttons($('ids'),m.objects,false,m); buttons($('hits'),m.objects,true,m);
    const key = JSON.stringify(m.events);
    if ($('events').dataset.log !== key) {
        $('events').replaceChildren(...m.events.map(e => {
            const li=document.createElement('li'), id=document.createElement('b'), dir=document.createElement('span'), at=document.createElement('time');
            id.textContent=(e.label ? e.label+' ' : '')+'#'+e.id; dir.className='direction'; dir.textContent=e.direction==='up'?'\u2191 Up':'\u2193 Down'; at.textContent=e.at;
            li.append(id, dir, at); return li;
        }));
        $('events').dataset.log=key;
    }
    $('empty-log').hidden=!!m.events.length;
    if(document.activeElement !== $('line')) $('line').value=Math.round(100*m.tripwire_y/m.height);
    $('line-value').textContent=$('line').value+'%';
    $('algorithm').value=m.algorithm;
    $('detector').value=m.detector;
    $('detector-time').textContent=m.frame && m.latency_ms ? `Processing: ${m.latency_ms} ms/frame.` : ''; 
}
async function control(path, body) {
    if (!metrics) return;
    const rev=metrics.revision, n=++actionSeq;
    try {
        const m=await api(path,{...body,revision:rev});
        if(metrics?.revision===rev && actionSeq===n) {render(m); $('message').textContent='';}
    } catch(e) { if(metrics?.revision===rev) error(e); }
}
async function lock(id) {
    await control('target',{id});
    if(id !== null && metrics?.target.id===id && paused && cue) {cue=false; togglePlay();}
}
function transport() {
    $('play').hidden=!isDemo() && source.value!=='local_video'; $('play').disabled=ended;
    $('play').textContent=paused?'Play':'Pause';
    $('restart').textContent=source.value==='local_video'?'Choose file':isDemo()?'Replay':'Reconnect';
}
function togglePlay() {
    if(ended) return;
    paused=!paused; cue=false;
    if(source.value==='local_video') {if(paused) video.pause(); else video.play().catch(error);}
    note(paused?'Paused / choose a visible object':'Playing'); transport();
}
$('play').onclick=togglePlay;
async function pump(gen) {
    if(gen!==generation) return;
    const delay=isNetwork()?100:30;
    try {
        if (!paused && !ended) {
            let packet; const seq=actionSeq;
            if(isBrowser()) {
                const clock=video.currentTime;
                if(video.readyState>=2 && clock>lastTime) {
                    lastTime=clock;
                    const scale=Math.min(1,800/video.videoWidth,500/video.videoHeight);
                    canvas.width=Math.round(video.videoWidth*scale); canvas.height=Math.round(video.videoHeight*scale);
                    canvas.getContext('2d').drawImage(video,0,0,canvas.width,canvas.height);
                    packet=await api('process_browser_frame',{image:canvas.toDataURL('image/jpeg',.8),time:clock,revision:metrics.revision});
                } else if(video.ended) packet={ended:true};
            } else packet=await api(`frame?revision=${metrics.revision}`);
            if(gen!==generation) return;
            if(seq!==actionSeq) packet=null;
            if(packet?.ended) {ended=true;note('Clip ended / final observations');transport();}
            else if(packet?.waiting) {
                render(packet.metrics); image.hidden=true; $('placeholder').hidden=false;
                const msg=packet.metrics.connection==='reconnecting'?'Feed unavailable / retrying automatically':'Connecting to CCTV...';
                $('placeholder').textContent=msg; note(msg);
            } else if(packet?.annotated_frame) {
                const m=packet.metrics; image.src=packet.annotated_frame; image.hidden=false; $('placeholder').hidden=true;
                $('picture').parentElement.style.aspectRatio=`${m.width} / ${m.height}`;
                $('picture').style.setProperty('--ratio', m.width/m.height);
                render(m);
                if(cue && m.frame>=42 && m.objects.length>=(source.value==='traffic_multi_object'?2:1)) {
                    paused=true;note('Paused / select an object to follow');transport();
                } else if(!paused) note(isNetwork()?'Live CCTV / connected':isDemo()?'Simulated traffic / playing':source.value==='local_video'?'Recorded footage / playing':'Live webcam / connected');
            }
        }
    } catch(e) {if(gen===generation){error(e);note('Feed stopped / reopen the source');}return;}
    if(gen===generation && !ended) timer=setTimeout(()=>pump(gen),delay);
}
async function openSource() {
    const gen=++generation, src=source.value;
    clearTimeout(timer); video.pause(); video.srcObject?.getTracks().forEach(t=>t.stop());video.srcObject=null;
    video.removeAttribute('src');video.load(); if(fileUrl) URL.revokeObjectURL(fileUrl);fileUrl=null;
    metrics=null; paused=false;ended=false;cue=isDemo();lastTime=-1;$('message').textContent='';image.hidden=true;
    $('ids').replaceChildren();$('hits').replaceChildren();$('placeholder').hidden=false;$('placeholder').textContent='Opening source...';note('Opening source...');transport();
    $('file').hidden=src!=='local_video';
    const {provider, portal}=sourceGroup();
    $('source-type').textContent=provider?source.selectedOptions[0].parentElement.label:isDemo()?'Simulation':src==='local_video'?'Recorded video':isNetwork()?'CCTV stream':'Webcam';
    $('credit').textContent=isDemo()?'Simulated footage. Speed uses the demo road calibration.':'Uncalibrated footage. Speed is measured in image pixels per second.';
    $('provider').hidden=!provider;
    if(provider){$('provider').textContent=provider; $('provider').href=portal;} else $('provider').removeAttribute('href');
    try {
        const m=await api('set_source',{source:src}); if(gen!==generation) return;render(m);
        if(src==='local_video') {
            if(!$('file').files[0]) {note('Choose a video file');$('placeholder').textContent='Choose a video file';return;}
            fileUrl=URL.createObjectURL($('file').files[0]);video.src=fileUrl;await video.play();
        } else if(src==='browser_webcam') {
            const cam=await navigator.mediaDevices.getUserMedia({video:true,audio:false});
            if(gen!==generation) {cam.getTracks().forEach(t=>t.stop());return;}
            video.srcObject=cam;await video.play();
        }
        if(gen===generation) pump(gen);
    } catch(e){if(gen===generation){error(e);note('Source unavailable');$('placeholder').textContent='No video / choose another source';}}
}
source.onchange=openSource;$('file').onchange=openSource;
$('restart').onclick=()=>source.value==='local_video'?$('file').click():openSource();
$('release').onclick=()=>lock(null);$('reset').onclick=()=>control('reset_counter',{});
$('detector').onchange=()=>control('set_detector',{detector:$('detector').value});
$('algorithm').onchange=()=>control('set_algorithm',{algorithm:$('algorithm').value});
$('line').oninput=()=>{$('line-value').textContent=$('line').value+'%';};
$('line').onchange=()=>metrics && control('set_tripwire',{tripwire_y:Math.round(metrics.height*Number($('line').value)/100)});
$('expand').hidden=!document.fullscreenEnabled;
$('expand').onclick=async()=>{try {if(document.fullscreenElement) await document.exitFullscreen(); else await $('feed').requestFullscreen();} catch(e){error(e);}};
document.addEventListener('fullscreenchange',()=>{const label=document.fullscreenElement?'Exit full screen':'Expand camera feed'; $('expand').ariaLabel=label;$('expand').title=label;});
function updateClock(){const now=new Date();$('clock').dateTime=now.toISOString();$('clock').textContent=now.toISOString().slice(11,19)+' UTC';}
updateClock();setInterval(updateClock,1000);
function markSection(){for(const a of document.querySelectorAll('.mast nav a')) {if(a.hash===(location.hash||'#workspace')) a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');}}
markSection();window.addEventListener('hashchange',markSection);
openSource();
