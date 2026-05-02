<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100%" height="100%">
  <defs>
    <linearGradient id="orbitGrad" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" style="stop-color:#2854c5;stop-opacity:1" />
      <stop offset="100%" style="stop-color:#4f7ef7;stop-opacity:1" />
    </linearGradient>
      <filter id="iconShadow2" x="-10%" y="-10%" width="120%" height="120%">
      <feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#2854c5" flood-opacity="0.3"/>
    </filter>
  </defs>
  
  <circle cx="50" cy="50" r="45" fill="#ffffff" filter="url(#iconShadow2)"/>
  
  <circle cx="50" cy="50" r="25" fill="#f0f5ff"/>

  <path d="M 30,75 A 35,35 0 1,1 85,40" stroke="url(#orbitGrad)" stroke-width="8" fill="none" stroke-linecap="round"/>
  <path d="M 85,40 L 75,32 L 92,25 L 98,42 L 85,40 Z" fill="#4f7ef7"/>

  <path d="M 40 40 H 60 M 40 47 H 55 M 45 40 Q 56 40 56 48 Q 56 55 45 55 L 56 68" 
        stroke="#2854c5" stroke-width="3.5" fill="none" 
        stroke-linecap="round" stroke-linejoin="round" transform="translate(-1,-1)"/>
</svg>