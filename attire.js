// The colours and stuffs of everything worn: collars, crowns, horns, headdress (owner, 2026-12-14: "I don't like how accessories always stay the same colour. They shouldn't follow the same as the skin's
// transformations or they won't stick out, but they should also be transforming colour", "don't make it so boring though", "they don't all need to be the same solid colour - lame"). Two things change, on a clock of their own, as one tide that runs the other way from the skin's:
// the colour: every colour turns round the wheel, keeping how light it is and how far it lies from its neighbours, and keeps away from the colour the skin has;
// the stuff: opal, agate, oil on water, embers, mosaic, waves. Both by the bell and the minutes.
const WHEEL = `
  vec3 wheel(float t){ vec3 k = .5+.5*cos(6.28318*(t+vec3(0.,.36,.68))); return clamp(mix(vec3(dot(k,vec3(.33))),k,1.35),0.,1.); }      // the same wheel the skin is coloured from (spec in shaders.js)
  vec3 toLab(vec3 c){ vec3 m = pow(max(mat3(.4122,.2119,.0883,.5363,.6807,.2817,.0515,.1074,.6300)*c,0.),vec3(1./3.)); return mat3(.2105,1.9780,.0259,.7936,-2.4286,.7828,-.0041,.4506,-.8087)*m; }
  vec3 fromLab(vec3 c){ vec3 m = mat3(1.,1.,1.,.3963,-.1056,-.0895,.2158,-.0639,-1.2915)*c; m = m*m*m; return max(mat3(4.0767,-1.2685,-.0042,-3.3077,2.6098,-.7034,.2310,-.3413,1.7076)*m,0.); }
`;
export const ATTIRE = WHEEL + `
  uniform float uDress; vec3 wornNow;      // after attire(): the stuff now, the stuff that comes, how far it has come
  vec3 dressed(vec3 lab, float lap, float who, float skinHue, float t, vec2 piece){ float g = most(2.2), c = length(lab.yz), h = c>.004 ? atan(lab.z,lab.y) : 0.;
    float a = lap*2.39996+1.1*lean(who+lap*7.,92.); a = mod(a+PI,2.*PI)-PI; h += a*g+.55*g*bell(t*.21,who)+g*(1.9*lean(floor(piece.x*997.),94.+mod(lap,50.))+.95*sin(piece.y*2.6-t*.35+piece.x*40.)); lab.x += .20*g*(1.-lab.x)*(1.-lab.x);      // every bead, feather and scale its own colour, and the colour runs along it.       // a new palette lies far from the last; a third of the way round on arrival, the whole wheel at ten minutes
    float d = mod(h-skinHue+PI,2.*PI)-PI, near1 = exp(-d*d*3.); h = skinHue+d+(1.-abs(d)/PI)*1.05*d/sqrt(d*d+.16);      // away from the skin's colour
    c = max(c,.04+.06*g)*(1.+.20*g+.25*near1); c = min(c,.27); return vec3(min(lab.x*(1.+.16*near1),1.),c*cos(h),c*sin(h)); }
  float stuff(float lap, float who){ return mod(lap+floor(who*3.7),6.); }
  vec3 attire(vec3 col, float who, vec3 o, float t, vec2 piece){ int at = int(who)/200; vec4 coat = texelFetch(uCoats,ivec2(0,at),0); float tone = texelFetch(uCoats,ivec2(6,at),0).y; vec3 skin1 = mix(vec3(.56,.50,.60),coat.rgb*1.7+.03,.36)*mix(vec3(1.),wheel(tone+o.y*.12+.38)*1.8,.45), lab = toLab(col), s = toLab(skin1); float skinHue = atan(s.z,s.y);
    t += uDress; float turn = t/(17.*exp2(.6*lean(who,91.)))+who*.77, lap = floor(turn), tide = smoothstep(.45,1.,fract(turn))*1.5-.25;
    float coast = .5-.30*sin(o.y*1.5+who)+.16*sin(abs(o.x)*4.+o.z*3.+who*2.), come = smoothstep(-.10,.10,tide-coast); wornNow = vec3(stuff(lap,who),stuff(lap+1.,who),come);
    vec3 a = come<.999 ? fromLab(dressed(lab,lap,who,skinHue,t,piece)) : vec3(0.), b = come>.001 ? fromLab(dressed(lab,lap+1.,who,skinHue,t,piece)) : vec3(0.); return mix(a,b,come); }
`;
// The stuff itself, for a pixel. c: its colour; o: where on the body; u: how far along the piece; id: which piece; r: where the light it throws back comes from; w: the light it gives of its own
export const STUFF = WHEEL + `
  vec3 turned(vec3 c, float a){ vec3 l = toLab(c); float s = sin(a), k = cos(a); return fromLab(vec3(l.x,l.y*k-l.z*s,l.y*s+l.z*k)); }
  vec3 made(int kind, vec3 c, vec3 o, float u, float id, float nv, vec3 r, float t, float foot, out vec3 w){ w = vec3(0.); float lum = dot(c,vec3(.33)); o.x = abs(o.x);
    if (kind==0) { vec3 q = o*13.+id*19.; float see = fine(13.,foot), a = noise3(q+vec3(0.,t*.10,0.)), b = noise3(q*2.3+a*3.-t*.07); vec3 play = wheel(a*1.7+nv*.9+r.x*.35+t*.03); float fire1 = smoothstep(.48,.74,b)*see; w = play*fire1*(.16+.5*lum); return mix(c,c*.35+play*(.12+.75*lum),.25+.60*fire1); }      // opal: flakes of every colour that flash as you move
    if (kind==1) { float b = noise3(o*3.1+vec3(0.,t*.04,id))*2.6+u*1.3+.35*noise3(o*9.), x = b*3.2-t*.16, s = abs(fract(x)-.5)*2., k = floor(x); float see = fine(10.,foot); vec3 d = turned(c,1.25*sin(k*2.4+id*6.)); return mix(c,d*(.35+1.15*smoothstep(.05,.75,s)),see)+vec3(.55)*lum*smoothstep(.90,1.,s)*see; }      // agate: bands that travel, each its own colour
    if (kind==2) { vec3 f = wheel(nv*1.35+r.y*.45+.30*noise3(o*4.+t*.12)+t*.035+id*.12); w = f*(.05+.12*(1.-nv)); return mix(c*.45,f*(.18+.85*lum),.62); }      // oil on water: the colour hangs on where you stand
    if (kind==3) { float v1 = abs(noise3(o*8.+vec3(id*7.,-t*.22,0.))-.5), see = fine(9.,foot), vein = smoothstep(.07,.0,v1)*see, pulse = .45+.55*sin(u*8.-t*2.1+id*20.); vec3 e = turned(max(c,lum*.6),2.5); e /= max(max(e.r,e.g),max(e.b,.08)); w = e*(vein*(.35+.55*pulse)+.05); return c*mix(.62,.30,vein); }      // embers: dark, with light of the other colour running through its cracks
    if (kind==4) { float own = floor(id*211.), beat = t*.35+own*.618; float k = floor(beat), f = smoothstep(.55,1.,fract(beat)); float a = 1.7*sin(k*2.4+own), b = 1.7*sin((k+1.)*2.4+own); w = c*.10*sin(f*PI); return turned(c,mix(a,b,f))*(1.+.35*sin(f*PI)); }      // mosaic: every piece its own colour, turning over one after the other
    if (kind==5) { float d = length(o-vec3(0.,-.4,.5)), x = d*3.4-t*.42+.6*noise3(o*2.4+t*.05); float crest = pow(.5+.5*cos(6.28318*x),6.); vec3 e = turned(c,2.2*sin(x*1.1)); w = e*crest*.20; return mix(e,e*1.45+.06,crest); }      // waves of colour that go out from the face over everything it wears
    return c; }
`;
