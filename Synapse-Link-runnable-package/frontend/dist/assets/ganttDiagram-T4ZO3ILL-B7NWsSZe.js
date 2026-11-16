import{s as e,t}from"./chunk-Dbmb9Khs.js";import{B as n,C as r,V as i,W as o,_ as s,a as h,b as g,c as _,s as b,v as x}from"./chunk-ICPOFSXX-B2tT9p9s.js";import{I as S,N as C,O as w,P as T}from"./src-Bmm76SQl.js";import{t as E}from"./linear-enSDe7Sp.js";import{t as D}from"./dist-lnReozrz.js";import{h as O}from"./chunk-5PVQY5BW-CEhtCBgL.js";import{$t as k,Gt as A,Ht as j,Jt as M,Kt as N,Qt as P,Ut as F,Vt as I,Wt as L,Xt as ee,Yt as R,Zt as z,an as te,en as ne,in as re,on as ie,qt as ae,rn as oe,sn as se,tn as ce}from"./index-3fhC26nD.js";var le=t(((e,t)=>{(function(n,r){typeof e==`object`&&t!==void 0?t.exports=r():typeof define==`function`&&define.amd?define(r):(n=typeof globalThis<`u`?globalThis:n||self).dayjs_plugin_isoWeek=r()})(e,(function(){var e=`day`;return function(t,n,r){var a=function(t){return t.add(4-t.isoWeekday(),e)},i=n.prototype;i.isoWeekYear=function(){return a(this).year()},i.isoWeek=function(t){if(!this.$utils().u(t))return this.add(7*(t-this.isoWeek()),e);var n,i,o,s,h=a(this),g=(n=this.isoWeekYear(),i=this.$u,o=(i?r.utc:r)().year(n).startOf(`year`),s=4-o.isoWeekday(),o.isoWeekday()>4&&(s+=7),o.add(s,e));return h.diff(g,`week`)+1},i.isoWeekday=function(e){return this.$utils().u(e)?this.day()||7:this.day(this.day()%7?e:e-7)};var o=i.startOf;i.startOf=function(e,t){var n=this.$utils(),r=!!n.u(t)||t;return n.p(e)===`isoweek`?r?this.date(this.date()-(this.isoWeekday()-1)).startOf(`day`):this.date(this.date()-1-(this.isoWeekday()-1)+7).endOf(`day`):o.bind(this)(e,t)}}}))})),ue=t(((e,t)=>{(function(n,r){typeof e==`object`&&t!==void 0?t.exports=r():typeof define==`function`&&define.amd?define(r):(n=typeof globalThis<`u`?globalThis:n||self).dayjs_plugin_customParseFormat=r()})(e,(function(){var e={LTS:`h:mm:ss A`,LT:`h:mm A`,L:`MM/DD/YYYY`,LL:`MMMM D, YYYY`,LLL:`MMMM D, YYYY h:mm A`,LLLL:`dddd, MMMM D, YYYY h:mm A`},t=/(\[[^[]*\])|([-_:/.,()\s]+)|(A|a|Q|YYYY|YY?|ww?|MM?M?M?|Do|DD?|hh?|HH?|mm?|ss?|S{1,3}|z|ZZ?)/g,n=/\d/,r=/\d\d/,i=/\d\d?/,o=/\d*[^-_:/,()\s\d]+/,s={},a=function(e){return(e=+e)+(e>68?1900:2e3)},f=function(e){return function(t){this[e]=+t}},h=[/[+-]\d\d:?(\d\d)?|Z/,function(e){(this.zone||={}).offset=function(e){if(!e||e===`Z`)return 0;var t=e.match(/([+-]|\d\d)/g),n=60*t[1]+(+t[2]||0);return n===0?0:t[0]===`+`?-n:n}(e)}],u=function(e){var t=s[e];return t&&(t.indexOf?t:t.s.concat(t.f))},d=function(e,t){var n,r=s.meridiem;if(r){for(var i=1;i<=24;i+=1)if(e.indexOf(r(i,0,t))>-1){n=i>12;break}}else n=e===(t?`pm`:`PM`);return n},g={A:[o,function(e){this.afternoon=d(e,!1)}],a:[o,function(e){this.afternoon=d(e,!0)}],Q:[n,function(e){this.month=3*(e-1)+1}],S:[n,function(e){this.milliseconds=100*e}],SS:[r,function(e){this.milliseconds=10*e}],SSS:[/\d{3}/,function(e){this.milliseconds=+e}],s:[i,f(`seconds`)],ss:[i,f(`seconds`)],m:[i,f(`minutes`)],mm:[i,f(`minutes`)],H:[i,f(`hours`)],h:[i,f(`hours`)],HH:[i,f(`hours`)],hh:[i,f(`hours`)],D:[i,f(`day`)],DD:[r,f(`day`)],Do:[o,function(e){var t=s.ordinal;if(this.day=e.match(/\d+/)[0],t)for(var n=1;n<=31;n+=1)t(n).replace(/\[|\]/g,``)===e&&(this.day=n)}],w:[i,f(`week`)],ww:[r,f(`week`)],M:[i,f(`month`)],MM:[r,f(`month`)],MMM:[o,function(e){var t=u(`months`),n=(u(`monthsShort`)||t.map((function(e){return e.slice(0,3)}))).indexOf(e)+1;if(n<1)throw Error();this.month=n%12||n}],MMMM:[o,function(e){var t=u(`months`).indexOf(e)+1;if(t<1)throw Error();this.month=t%12||t}],Y:[/[+-]?\d+/,f(`year`)],YY:[r,function(e){this.year=a(e)}],YYYY:[/\d{4}/,f(`year`)],Z:h,ZZ:h};function l(n){for(var r=n,i=s&&s.formats,o=(n=r.replace(/(\[[^\]]+])|(LTS?|l{1,4}|L{1,4})/g,(function(t,n,r){var o=r&&r.toUpperCase();return n||i[r]||e[r]||i[o].replace(/(\[[^\]]+])|(MMMM|MM|DD|dddd)/g,(function(e,t,n){return t||n.slice(1)}))}))).match(t),h=o.length,_=0;_<h;_+=1){var b=o[_],x=g[b],S=x&&x[0],C=x&&x[1];o[_]=C?{regex:S,parser:C}:b.replace(/^\[|\]$/g,``)}return function(e){for(var t={},n=0,r=0;n<h;n+=1){var i=o[n];if(typeof i==`string`)r+=i.length;else{var s=i.regex,g=i.parser,_=e.slice(r),b=s.exec(_)[0];g.call(t,b),e=e.replace(b,``)}}return function(e){var t=e.afternoon;if(t!==void 0){var n=e.hours;t?n<12&&(e.hours+=12):n===12&&(e.hours=0),delete e.afternoon}}(t),t}}return function(e,t,n){n.p.customParseFormat=!0,e&&e.parseTwoDigitYear&&(a=e.parseTwoDigitYear);var r=t.prototype,i=r.parse;r.parse=function(e){var t=e.date,r=e.utc,o=e.args;this.$u=r;var h=o[1];if(typeof h==`string`){var g=!0===o[2],_=!0===o[3],b=g||_,x=o[2];_&&(x=o[2]),s=this.$locale(),!g&&x&&(s=n.Ls[x]),this.$d=function(e,t,n,r){try{if([`x`,`X`].indexOf(t)>-1)return new Date((t===`X`?1e3:1)*e);var i=l(t)(e),o=i.year,s=i.month,h=i.day,g=i.hours,_=i.minutes,b=i.seconds,x=i.milliseconds,S=i.zone,C=i.week,w=new Date,T=h||(o||s?1:w.getDate()),E=o||w.getFullYear(),D=0;o&&!s||(D=s>0?s-1:w.getMonth());var O,k=g||0,A=_||0,j=b||0,M=x||0;return S?new Date(Date.UTC(E,D,T,k,A,j,M+60*S.offset*1e3)):n?new Date(Date.UTC(E,D,T,k,A,j,M)):(O=new Date(E,D,T,k,A,j,M),C&&(O=r(O).week(C).toDate()),O)}catch{return new Date(``)}}(t,h,r,n),this.init(),x&&!0!==x&&(this.$L=this.locale(x).$L),b&&t!=this.format(h)&&(this.$d=new Date(``)),s={}}else if(h instanceof Array)for(var S=h.length,C=1;C<=S;C+=1){o[1]=h[C-1];var w=n.apply(this,o);if(w.isValid()){this.$d=w.$d,this.$L=w.$L,this.init();break}C===S&&(this.$d=new Date(``))}else i.call(this,e)}}}))})),de=t(((e,t)=>{(function(n,r){typeof e==`object`&&t!==void 0?t.exports=r():typeof define==`function`&&define.amd?define(r):(n=typeof globalThis<`u`?globalThis:n||self).dayjs_plugin_advancedFormat=r()})(e,(function(){return function(e,t){var n=t.prototype,r=n.format;n.format=function(e){var t=this,n=this.$locale();if(!this.isValid())return r.bind(this)(e);var i=this.$utils(),o=(e||`YYYY-MM-DDTHH:mm:ssZ`).replace(/\[([^\]]+)]|Q|wo|ww|w|WW|W|zzz|z|gggg|GGGG|Do|X|x|k{1,2}|S/g,(function(e){switch(e){case`Q`:return Math.ceil((t.$M+1)/3);case`Do`:return n.ordinal(t.$D);case`gggg`:return t.weekYear();case`GGGG`:return t.isoWeekYear();case`wo`:return n.ordinal(t.week(),`W`);case`w`:case`ww`:return i.s(t.week(),e===`w`?1:2,`0`);case`W`:case`WW`:return i.s(t.isoWeek(),e===`W`?1:2,`0`);case`k`:case`kk`:return i.s(String(t.$H===0?24:t.$H),e===`k`?1:2,`0`);case`X`:return Math.floor(t.$d.getTime()/1e3);case`x`:return t.$d.getTime();case`z`:return`[`+t.offsetName()+`]`;case`zzz`:return`[`+t.offsetName(`long`)+`]`;default:return e}}));return r.bind(this)(o)}}}))})),fe=t(((e,t)=>{(function(n,r){typeof e==`object`&&t!==void 0?t.exports=r():typeof define==`function`&&define.amd?define(r):(n=typeof globalThis<`u`?globalThis:n||self).dayjs_plugin_duration=r()})(e,(function(){var e,t,n=1e3,r=6e4,i=36e5,o=864e5,s=/\[([^\]]+)]|Y{1,4}|M{1,4}|D{1,2}|d{1,4}|H{1,2}|h{1,2}|a|A|m{1,2}|s{1,2}|Z{1,2}|SSS/g,h=31536e6,g=2628e6,_=/^(-|\+)?P(?:([-+]?[0-9,.]*)Y)?(?:([-+]?[0-9,.]*)M)?(?:([-+]?[0-9,.]*)W)?(?:([-+]?[0-9,.]*)D)?(?:T(?:([-+]?[0-9,.]*)H)?(?:([-+]?[0-9,.]*)M)?(?:([-+]?[0-9,.]*)S)?)?$/,b={years:h,months:g,days:o,hours:i,minutes:r,seconds:n,milliseconds:1,weeks:6048e5},c=function(e){return e instanceof x},f=function(e,t,n){return new x(e,n,t.$l)},m=function(e){return t.p(e)+`s`},l=function(e){return e<0},$=function(e){return l(e)?Math.ceil(e):Math.floor(e)},y=function(e){return Math.abs(e)},v=function(e,t){return e?l(e)?{negative:!0,format:``+y(e)+t}:{negative:!1,format:``+e+t}:{negative:!1,format:``}},x=function(){function l(e,t,n){var r=this;if(this.$d={},this.$l=n,e===void 0&&(this.$ms=0,this.parseFromMilliseconds()),t)return f(e*b[m(t)],this);if(typeof e==`number`)return this.$ms=e,this.parseFromMilliseconds(),this;if(typeof e==`object`)return Object.keys(e).forEach((function(t){r.$d[m(t)]=e[t]})),this.calMilliseconds(),this;if(typeof e==`string`){var i=e.match(_);if(i){var o=i.slice(2).map((function(e){return e==null?0:Number(e)}));return this.$d.years=o[0],this.$d.months=o[1],this.$d.weeks=o[2],this.$d.days=o[3],this.$d.hours=o[4],this.$d.minutes=o[5],this.$d.seconds=o[6],this.calMilliseconds(),this}}return this}var x=l.prototype;return x.calMilliseconds=function(){var e=this;this.$ms=Object.keys(this.$d).reduce((function(t,n){return t+(e.$d[n]||0)*b[n]}),0)},x.parseFromMilliseconds=function(){var e=this.$ms;this.$d.years=$(e/h),e%=h,this.$d.months=$(e/g),e%=g,this.$d.days=$(e/o),e%=o,this.$d.hours=$(e/i),e%=i,this.$d.minutes=$(e/r),e%=r,this.$d.seconds=$(e/n),e%=n,this.$d.milliseconds=e},x.toISOString=function(){var e=v(this.$d.years,`Y`),t=v(this.$d.months,`M`),n=+this.$d.days||0;this.$d.weeks&&(n+=7*this.$d.weeks);var r=v(n,`D`),i=v(this.$d.hours,`H`),o=v(this.$d.minutes,`M`),s=this.$d.seconds||0;this.$d.milliseconds&&(s+=this.$d.milliseconds/1e3,s=Math.round(1e3*s)/1e3);var h=v(s,`S`),g=e.negative||t.negative||r.negative||i.negative||o.negative||h.negative,_=i.format||o.format||h.format?`T`:``,b=(g?`-`:``)+`P`+e.format+t.format+r.format+_+i.format+o.format+h.format;return b===`P`||b===`-P`?`P0D`:b},x.toJSON=function(){return this.toISOString()},x.format=function(e){var n=e||`YYYY-MM-DDTHH:mm:ss`,r={Y:this.$d.years,YY:t.s(this.$d.years,2,`0`),YYYY:t.s(this.$d.years,4,`0`),M:this.$d.months,MM:t.s(this.$d.months,2,`0`),D:this.$d.days,DD:t.s(this.$d.days,2,`0`),H:this.$d.hours,HH:t.s(this.$d.hours,2,`0`),m:this.$d.minutes,mm:t.s(this.$d.minutes,2,`0`),s:this.$d.seconds,ss:t.s(this.$d.seconds,2,`0`),SSS:t.s(this.$d.milliseconds,3,`0`)};return n.replace(s,(function(e,t){return t||String(r[e])}))},x.as=function(e){return this.$ms/b[m(e)]},x.get=function(e){var t=this.$ms,n=m(e);return n===`milliseconds`?t%=1e3:t=n===`weeks`?$(t/b[n]):this.$d[n],t||0},x.add=function(e,t,n){var r;return r=t?e*b[m(t)]:c(e)?e.$ms:f(e,this).$ms,f(this.$ms+r*(n?-1:1),this)},x.subtract=function(e,t){return this.add(e,t,!0)},x.locale=function(e){var t=this.clone();return t.$l=e,t},x.clone=function(){return f(this.$ms,this)},x.humanize=function(t){return e().add(this.$ms,`ms`).locale(this.$l).fromNow(!t)},x.valueOf=function(){return this.asMilliseconds()},x.milliseconds=function(){return this.get(`milliseconds`)},x.asMilliseconds=function(){return this.as(`milliseconds`)},x.seconds=function(){return this.get(`seconds`)},x.asSeconds=function(){return this.as(`seconds`)},x.minutes=function(){return this.get(`minutes`)},x.asMinutes=function(){return this.as(`minutes`)},x.hours=function(){return this.get(`hours`)},x.asHours=function(){return this.as(`hours`)},x.days=function(){return this.get(`days`)},x.asDays=function(){return this.as(`days`)},x.weeks=function(){return this.get(`weeks`)},x.asWeeks=function(){return this.as(`weeks`)},x.months=function(){return this.get(`months`)},x.asMonths=function(){return this.as(`months`)},x.years=function(){return this.get(`years`)},x.asYears=function(){return this.as(`years`)},l}(),p=function(e,t,n){return e.add(t.years()*n,`y`).add(t.months()*n,`M`).add(t.days()*n,`d`).add(t.hours()*n,`h`).add(t.minutes()*n,`m`).add(t.seconds()*n,`s`).add(t.milliseconds()*n,`ms`)};return function(n,r,i){e=i,t=i().$utils(),i.duration=function(e,t){return f(e,{$l:i.locale()},t)},i.isDuration=c;var o=r.prototype.add,s=r.prototype.subtract;r.prototype.add=function(e,t){return c(e)?p(this,e,1):o.bind(this)(e,t)},r.prototype.subtract=function(e,t){return c(e)?p(this,e,-1):s.bind(this)(e,t)}}}))})),pe=D(),B=e(S(),1),me=e(le(),1),he=e(ue(),1),ge=e(de(),1),_e=e(fe(),1),ve=(function(){var e=C(function(e,t,n,r){for(n||={},r=e.length;r--;n[e[r]]=t);return n},`o`),t=[6,8,10,12,13,14,15,16,17,18,20,21,22,23,24,25,26,27,28,29,30,31,33,35,36,38,40],n=[1,26],r=[1,27],i=[1,28],o=[1,29],s=[1,30],h=[1,31],g=[1,32],_=[1,33],b=[1,34],x=[1,9],S=[1,10],w=[1,11],T=[1,12],E=[1,13],D=[1,14],O=[1,15],k=[1,16],A=[1,19],j=[1,20],M=[1,21],N=[1,22],P=[1,23],F=[1,25],I=[1,35],L={trace:C(function trace(){},`trace`),yy:{},symbols_:{error:2,start:3,gantt:4,document:5,EOF:6,line:7,SPACE:8,statement:9,NL:10,weekday:11,weekday_monday:12,weekday_tuesday:13,weekday_wednesday:14,weekday_thursday:15,weekday_friday:16,weekday_saturday:17,weekday_sunday:18,weekend:19,weekend_friday:20,weekend_saturday:21,dateFormat:22,inclusiveEndDates:23,topAxis:24,axisFormat:25,tickInterval:26,excludes:27,includes:28,todayMarker:29,title:30,acc_title:31,acc_title_value:32,acc_descr:33,acc_descr_value:34,acc_descr_multiline_value:35,section:36,clickStatement:37,taskTxt:38,taskData:39,click:40,callbackname:41,callbackargs:42,href:43,clickStatementDebug:44,$accept:0,$end:1},terminals_:{2:`error`,4:`gantt`,6:`EOF`,8:`SPACE`,10:`NL`,12:`weekday_monday`,13:`weekday_tuesday`,14:`weekday_wednesday`,15:`weekday_thursday`,16:`weekday_friday`,17:`weekday_saturday`,18:`weekday_sunday`,20:`weekend_friday`,21:`weekend_saturday`,22:`dateFormat`,23:`inclusiveEndDates`,24:`topAxis`,25:`axisFormat`,26:`tickInterval`,27:`excludes`,28:`includes`,29:`todayMarker`,30:`title`,31:`acc_title`,32:`acc_title_value`,33:`acc_descr`,34:`acc_descr_value`,35:`acc_descr_multiline_value`,36:`section`,38:`taskTxt`,39:`taskData`,40:`click`,41:`callbackname`,42:`callbackargs`,43:`href`},productions_:[0,[3,3],[5,0],[5,2],[7,2],[7,1],[7,1],[7,1],[11,1],[11,1],[11,1],[11,1],[11,1],[11,1],[11,1],[19,1],[19,1],[9,1],[9,1],[9,1],[9,1],[9,1],[9,1],[9,1],[9,1],[9,1],[9,1],[9,1],[9,2],[9,2],[9,1],[9,1],[9,1],[9,2],[37,2],[37,3],[37,3],[37,4],[37,3],[37,4],[37,2],[44,2],[44,3],[44,3],[44,4],[44,3],[44,4],[44,2]],performAction:C(function anonymous(e,t,n,r,i,o,s){var h=o.length-1;switch(i){case 1:return o[h-1];case 2:this.$=[];break;case 3:o[h-1].push(o[h]),this.$=o[h-1];break;case 4:case 5:this.$=o[h];break;case 6:case 7:this.$=[];break;case 8:r.setWeekday(`monday`);break;case 9:r.setWeekday(`tuesday`);break;case 10:r.setWeekday(`wednesday`);break;case 11:r.setWeekday(`thursday`);break;case 12:r.setWeekday(`friday`);break;case 13:r.setWeekday(`saturday`);break;case 14:r.setWeekday(`sunday`);break;case 15:r.setWeekend(`friday`);break;case 16:r.setWeekend(`saturday`);break;case 17:r.setDateFormat(o[h].substr(11)),this.$=o[h].substr(11);break;case 18:r.enableInclusiveEndDates(),this.$=o[h].substr(18);break;case 19:r.TopAxis(),this.$=o[h].substr(8);break;case 20:r.setAxisFormat(o[h].substr(11)),this.$=o[h].substr(11);break;case 21:r.setTickInterval(o[h].substr(13)),this.$=o[h].substr(13);break;case 22:r.setExcludes(o[h].substr(9)),this.$=o[h].substr(9);break;case 23:r.setIncludes(o[h].substr(9)),this.$=o[h].substr(9);break;case 24:r.setTodayMarker(o[h].substr(12)),this.$=o[h].substr(12);break;case 27:r.setDiagramTitle(o[h].substr(6)),this.$=o[h].substr(6);break;case 28:this.$=o[h].trim(),r.setAccTitle(this.$);break;case 29:case 30:this.$=o[h].trim(),r.setAccDescription(this.$);break;case 31:r.addSection(o[h].substr(8)),this.$=o[h].substr(8);break;case 33:r.addTask(o[h-1],o[h]),this.$=`task`;break;case 34:this.$=o[h-1],r.setClickEvent(o[h-1],o[h],null);break;case 35:this.$=o[h-2],r.setClickEvent(o[h-2],o[h-1],o[h]);break;case 36:this.$=o[h-2],r.setClickEvent(o[h-2],o[h-1],null),r.setLink(o[h-2],o[h]);break;case 37:this.$=o[h-3],r.setClickEvent(o[h-3],o[h-2],o[h-1]),r.setLink(o[h-3],o[h]);break;case 38:this.$=o[h-2],r.setClickEvent(o[h-2],o[h],null),r.setLink(o[h-2],o[h-1]);break;case 39:this.$=o[h-3],r.setClickEvent(o[h-3],o[h-1],o[h]),r.setLink(o[h-3],o[h-2]);break;case 40:this.$=o[h-1],r.setLink(o[h-1],o[h]);break;case 41:case 47:this.$=o[h-1]+` `+o[h];break;case 42:case 43:case 45:this.$=o[h-2]+` `+o[h-1]+` `+o[h];break;case 44:case 46:this.$=o[h-3]+` `+o[h-2]+` `+o[h-1]+` `+o[h];break}},`anonymous`),table:[{3:1,4:[1,2]},{1:[3]},e(t,[2,2],{5:3}),{6:[1,4],7:5,8:[1,6],9:7,10:[1,8],11:17,12:n,13:r,14:i,15:o,16:s,17:h,18:g,19:18,20:_,21:b,22:x,23:S,24:w,25:T,26:E,27:D,28:O,29:k,30:A,31:j,33:M,35:N,36:P,37:24,38:F,40:I},e(t,[2,7],{1:[2,1]}),e(t,[2,3]),{9:36,11:17,12:n,13:r,14:i,15:o,16:s,17:h,18:g,19:18,20:_,21:b,22:x,23:S,24:w,25:T,26:E,27:D,28:O,29:k,30:A,31:j,33:M,35:N,36:P,37:24,38:F,40:I},e(t,[2,5]),e(t,[2,6]),e(t,[2,17]),e(t,[2,18]),e(t,[2,19]),e(t,[2,20]),e(t,[2,21]),e(t,[2,22]),e(t,[2,23]),e(t,[2,24]),e(t,[2,25]),e(t,[2,26]),e(t,[2,27]),{32:[1,37]},{34:[1,38]},e(t,[2,30]),e(t,[2,31]),e(t,[2,32]),{39:[1,39]},e(t,[2,8]),e(t,[2,9]),e(t,[2,10]),e(t,[2,11]),e(t,[2,12]),e(t,[2,13]),e(t,[2,14]),e(t,[2,15]),e(t,[2,16]),{41:[1,40],43:[1,41]},e(t,[2,4]),e(t,[2,28]),e(t,[2,29]),e(t,[2,33]),e(t,[2,34],{42:[1,42],43:[1,43]}),e(t,[2,40],{41:[1,44]}),e(t,[2,35],{43:[1,45]}),e(t,[2,36]),e(t,[2,38],{42:[1,46]}),e(t,[2,37]),e(t,[2,39])],defaultActions:{},parseError:C(function parseError(e,t){if(t.recoverable)this.trace(e);else{var n=Error(e);throw n.hash=t,n}},`parseError`),parse:C(function parse(e){var t=this,n=[0],r=[],i=[null],o=[],s=this.table,h=``,g=0,_=0,b=0,x=2,S=1,w=o.slice.call(arguments,1),T=Object.create(this.lexer),E={yy:{}};for(var D in this.yy)Object.prototype.hasOwnProperty.call(this.yy,D)&&(E.yy[D]=this.yy[D]);T.setInput(e,E.yy),E.yy.lexer=T,E.yy.parser=this,T.yylloc===void 0&&(T.yylloc={});var O=T.yylloc;o.push(O);var k=T.options&&T.options.ranges;typeof E.yy.parseError==`function`?this.parseError=E.yy.parseError:this.parseError=Object.getPrototypeOf(this).parseError;function popStack(e){n.length-=2*e,i.length-=e,o.length-=e}C(popStack,`popStack`);function lex(){var e=r.pop()||T.lex()||S;return typeof e!=`number`&&(e instanceof Array&&(r=e,e=r.pop()),e=t.symbols_[e]||e),e}C(lex,`lex`);for(var A,j,M,N,P,F={},I,L,ee,R;;){if(M=n[n.length-1],this.defaultActions[M]?N=this.defaultActions[M]:(A??=lex(),N=s[M]&&s[M][A]),N===void 0||!N.length||!N[0]){var z=``;for(I in R=[],s[M])this.terminals_[I]&&I>x&&R.push(`'`+this.terminals_[I]+`'`);z=T.showPosition?`Parse error on line `+(g+1)+`:
`+T.showPosition()+`
Expecting `+R.join(`, `)+`, got '`+(this.terminals_[A]||A)+`'`:`Parse error on line `+(g+1)+`: Unexpected `+(A==S?`end of input`:`'`+(this.terminals_[A]||A)+`'`),this.parseError(z,{text:T.match,token:this.terminals_[A]||A,line:T.yylineno,loc:O,expected:R})}if(N[0]instanceof Array&&N.length>1)throw Error(`Parse Error: multiple actions possible at state: `+M+`, token: `+A);switch(N[0]){case 1:n.push(A),i.push(T.yytext),o.push(T.yylloc),n.push(N[1]),A=null,j?(A=j,j=null):(_=T.yyleng,h=T.yytext,g=T.yylineno,O=T.yylloc,b>0&&b--);break;case 2:if(L=this.productions_[N[1]][1],F.$=i[i.length-L],F._$={first_line:o[o.length-(L||1)].first_line,last_line:o[o.length-1].last_line,first_column:o[o.length-(L||1)].first_column,last_column:o[o.length-1].last_column},k&&(F._$.range=[o[o.length-(L||1)].range[0],o[o.length-1].range[1]]),P=this.performAction.apply(F,[h,_,g,E.yy,N[1],i,o].concat(w)),P!==void 0)return P;L&&(n=n.slice(0,-1*L*2),i=i.slice(0,-1*L),o=o.slice(0,-1*L)),n.push(this.productions_[N[1]][0]),i.push(F.$),o.push(F._$),ee=s[n[n.length-2]][n[n.length-1]],n.push(ee);break;case 3:return!0}}return!0},`parse`)};L.lexer=(function(){return{EOF:1,parseError:C(function parseError(e,t){if(this.yy.parser)this.yy.parser.parseError(e,t);else throw Error(e)},`parseError`),setInput:C(function(e,t){return this.yy=t||this.yy||{},this._input=e,this._more=this._backtrack=this.done=!1,this.yylineno=this.yyleng=0,this.yytext=this.matched=this.match=``,this.conditionStack=[`INITIAL`],this.yylloc={first_line:1,first_column:0,last_line:1,last_column:0},this.options.ranges&&(this.yylloc.range=[0,0]),this.offset=0,this},`setInput`),input:C(function(){var e=this._input[0];return this.yytext+=e,this.yyleng++,this.offset++,this.match+=e,this.matched+=e,e.match(/(?:\r\n?|\n).*/g)?(this.yylineno++,this.yylloc.last_line++):this.yylloc.last_column++,this.options.ranges&&this.yylloc.range[1]++,this._input=this._input.slice(1),e},`input`),unput:C(function(e){var t=e.length,n=e.split(/(?:\r\n?|\n)/g);this._input=e+this._input,this.yytext=this.yytext.substr(0,this.yytext.length-t),this.offset-=t;var r=this.match.split(/(?:\r\n?|\n)/g);this.match=this.match.substr(0,this.match.length-1),this.matched=this.matched.substr(0,this.matched.length-1),n.length-1&&(this.yylineno-=n.length-1);var i=this.yylloc.range;return this.yylloc={first_line:this.yylloc.first_line,last_line:this.yylineno+1,first_column:this.yylloc.first_column,last_column:n?(n.length===r.length?this.yylloc.first_column:0)+r[r.length-n.length].length-n[0].length:this.yylloc.first_column-t},this.options.ranges&&(this.yylloc.range=[i[0],i[0]+this.yyleng-t]),this.yyleng=this.yytext.length,this},`unput`),more:C(function(){return this._more=!0,this},`more`),reject:C(function(){if(this.options.backtrack_lexer)this._backtrack=!0;else return this.parseError(`Lexical error on line `+(this.yylineno+1)+`. You can only invoke reject() in the lexer when the lexer is of the backtracking persuasion (options.backtrack_lexer = true).
`+this.showPosition(),{text:``,token:null,line:this.yylineno});return this},`reject`),less:C(function(e){this.unput(this.match.slice(e))},`less`),pastInput:C(function(){var e=this.matched.substr(0,this.matched.length-this.match.length);return(e.length>20?`...`:``)+e.substr(-20).replace(/\n/g,``)},`pastInput`),upcomingInput:C(function(){var e=this.match;return e.length<20&&(e+=this._input.substr(0,20-e.length)),(e.substr(0,20)+(e.length>20?`...`:``)).replace(/\n/g,``)},`upcomingInput`),showPosition:C(function(){var e=this.pastInput(),t=Array(e.length+1).join(`-`);return e+this.upcomingInput()+`
`+t+`^`},`showPosition`),test_match:C(function(e,t){var n,r,i;if(this.options.backtrack_lexer&&(i={yylineno:this.yylineno,yylloc:{first_line:this.yylloc.first_line,last_line:this.last_line,first_column:this.yylloc.first_column,last_column:this.yylloc.last_column},yytext:this.yytext,match:this.match,matches:this.matches,matched:this.matched,yyleng:this.yyleng,offset:this.offset,_more:this._more,_input:this._input,yy:this.yy,conditionStack:this.conditionStack.slice(0),done:this.done},this.options.ranges&&(i.yylloc.range=this.yylloc.range.slice(0))),r=e[0].match(/(?:\r\n?|\n).*/g),r&&(this.yylineno+=r.length),this.yylloc={first_line:this.yylloc.last_line,last_line:this.yylineno+1,first_column:this.yylloc.last_column,last_column:r?r[r.length-1].length-r[r.length-1].match(/\r?\n?/)[0].length:this.yylloc.last_column+e[0].length},this.yytext+=e[0],this.match+=e[0],this.matches=e,this.yyleng=this.yytext.length,this.options.ranges&&(this.yylloc.range=[this.offset,this.offset+=this.yyleng]),this._more=!1,this._backtrack=!1,this._input=this._input.slice(e[0].length),this.matched+=e[0],n=this.performAction.call(this,this.yy,this,t,this.conditionStack[this.conditionStack.length-1]),this.done&&this._input&&(this.done=!1),n)return n;if(this._backtrack){for(var o in i)this[o]=i[o];return!1}return!1},`test_match`),next:C(function(){if(this.done)return this.EOF;this._input||(this.done=!0);var e,t,n,r;this._more||(this.yytext=``,this.match=``);for(var i=this._currentRules(),o=0;o<i.length;o++)if(n=this._input.match(this.rules[i[o]]),n&&(!t||n[0].length>t[0].length)){if(t=n,r=o,this.options.backtrack_lexer){if(e=this.test_match(n,i[o]),e!==!1)return e;if(this._backtrack){t=!1;continue}else return!1}else if(!this.options.flex)break}return t?(e=this.test_match(t,i[r]),e===!1?!1:e):this._input===``?this.EOF:this.parseError(`Lexical error on line `+(this.yylineno+1)+`. Unrecognized text.
`+this.showPosition(),{text:``,token:null,line:this.yylineno})},`next`),lex:C(function lex(){return this.next()||this.lex()},`lex`),begin:C(function begin(e){this.conditionStack.push(e)},`begin`),popState:C(function popState(){return this.conditionStack.length-1>0?this.conditionStack.pop():this.conditionStack[0]},`popState`),_currentRules:C(function _currentRules(){return this.conditionStack.length&&this.conditionStack[this.conditionStack.length-1]?this.conditions[this.conditionStack[this.conditionStack.length-1]].rules:this.conditions.INITIAL.rules},`_currentRules`),topState:C(function topState(e){return e=this.conditionStack.length-1-Math.abs(e||0),e>=0?this.conditionStack[e]:`INITIAL`},`topState`),pushState:C(function pushState(e){this.begin(e)},`pushState`),stateStackSize:C(function stateStackSize(){return this.conditionStack.length},`stateStackSize`),options:{"case-insensitive":!0},performAction:C(function anonymous(e,t,n,r){switch(n){case 0:return this.begin(`open_directive`),`open_directive`;case 1:return this.begin(`acc_title`),31;case 2:return this.popState(),`acc_title_value`;case 3:return this.begin(`acc_descr`),33;case 4:return this.popState(),`acc_descr_value`;case 5:this.begin(`acc_descr_multiline`);break;case 6:this.popState();break;case 7:return`acc_descr_multiline_value`;case 8:break;case 9:break;case 10:break;case 11:return 10;case 12:break;case 13:break;case 14:this.begin(`href`);break;case 15:this.popState();break;case 16:return 43;case 17:this.begin(`callbackname`);break;case 18:this.popState();break;case 19:this.popState(),this.begin(`callbackargs`);break;case 20:return 41;case 21:this.popState();break;case 22:return 42;case 23:this.begin(`click`);break;case 24:this.popState();break;case 25:return 40;case 26:return 4;case 27:return 22;case 28:return 23;case 29:return 24;case 30:return 25;case 31:return 26;case 32:return 28;case 33:return 27;case 34:return 29;case 35:return 12;case 36:return 13;case 37:return 14;case 38:return 15;case 39:return 16;case 40:return 17;case 41:return 18;case 42:return 20;case 43:return 21;case 44:return`date`;case 45:return 30;case 46:return`accDescription`;case 47:return 36;case 48:return 38;case 49:return 39;case 50:return`:`;case 51:return 6;case 52:return`INVALID`}},`anonymous`),rules:[/^(?:%%\{)/i,/^(?:accTitle\s*:\s*)/i,/^(?:(?!\n||)*[^\n]*)/i,/^(?:accDescr\s*:\s*)/i,/^(?:(?!\n||)*[^\n]*)/i,/^(?:accDescr\s*\{\s*)/i,/^(?:[\}])/i,/^(?:[^\}]*)/i,/^(?:%%(?!\{)*[^\n]*)/i,/^(?:[^\}]%%*[^\n]*)/i,/^(?:%%*[^\n]*[\n]*)/i,/^(?:[\n]+)/i,/^(?:\s+)/i,/^(?:%[^\n]*)/i,/^(?:href[\s]+["])/i,/^(?:["])/i,/^(?:[^"]*)/i,/^(?:call[\s]+)/i,/^(?:\([\s]*\))/i,/^(?:\()/i,/^(?:[^(]*)/i,/^(?:\))/i,/^(?:[^)]*)/i,/^(?:click[\s]+)/i,/^(?:[\s\n])/i,/^(?:[^\s\n]*)/i,/^(?:gantt\b)/i,/^(?:dateFormat\s[^#\n;]+)/i,/^(?:inclusiveEndDates\b)/i,/^(?:topAxis\b)/i,/^(?:axisFormat\s[^#\n;]+)/i,/^(?:tickInterval\s[^#\n;]+)/i,/^(?:includes\s[^#\n;]+)/i,/^(?:excludes\s[^#\n;]+)/i,/^(?:todayMarker\s[^\n;]+)/i,/^(?:weekday\s+monday\b)/i,/^(?:weekday\s+tuesday\b)/i,/^(?:weekday\s+wednesday\b)/i,/^(?:weekday\s+thursday\b)/i,/^(?:weekday\s+friday\b)/i,/^(?:weekday\s+saturday\b)/i,/^(?:weekday\s+sunday\b)/i,/^(?:weekend\s+friday\b)/i,/^(?:weekend\s+saturday\b)/i,/^(?:\d\d\d\d-\d\d-\d\d\b)/i,/^(?:title\s[^\n]+)/i,/^(?:accDescription\s[^#\n;]+)/i,/^(?:section\s[^\n]+)/i,/^(?:[^:\n]+)/i,/^(?::[^#\n;]+)/i,/^(?::)/i,/^(?:$)/i,/^(?:.)/i],conditions:{acc_descr_multiline:{rules:[6,7],inclusive:!1},acc_descr:{rules:[4],inclusive:!1},acc_title:{rules:[2],inclusive:!1},callbackargs:{rules:[21,22],inclusive:!1},callbackname:{rules:[18,19,20],inclusive:!1},href:{rules:[15,16],inclusive:!1},click:{rules:[24,25],inclusive:!1},INITIAL:{rules:[0,1,3,5,8,9,10,11,12,13,14,17,23,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52],inclusive:!0}}}})();function Parser(){this.yy={}}return C(Parser,`Parser`),Parser.prototype=L,L.Parser=Parser,new Parser})();ve.parser=ve;var ye=ve;B.default.extend(me.default),B.default.extend(he.default),B.default.extend(ge.default);var be={friday:5,saturday:6},V=``,xe=``,Se=void 0,Ce=``,H=[],U=[],we=new Map,Te=[],W=[],G=``,Ee=``,De=[`active`,`done`,`crit`,`milestone`,`vert`],Oe=[],K=``,q=!1,ke=!1,Ae=`sunday`,je=`saturday`,Me=0,Ne=C(function(){Te=[],W=[],G=``,Oe=[],ft=0,ht=void 0,Y=void 0,X=[],V=``,xe=``,Ee=``,Se=void 0,Ce=``,H=[],U=[],q=!1,ke=!1,Me=0,we=new Map,K=``,h(),Ae=`sunday`,je=`saturday`},`clear`),Pe=C(function(e){K=e},`setDiagramId`),Fe=C(function(e){xe=e},`setAxisFormat`),Ie=C(function(){return xe},`getAxisFormat`),Le=C(function(e){Se=e},`setTickInterval`),Re=C(function(){return Se},`getTickInterval`),ze=C(function(e){Ce=e},`setTodayMarker`),Be=C(function(){return Ce},`getTodayMarker`),Ve=C(function(e){V=e},`setDateFormat`),He=C(function(){q=!0},`enableInclusiveEndDates`),Ue=C(function(){return q},`endDatesAreInclusive`),We=C(function(){ke=!0},`enableTopAxis`),Ge=C(function(){return ke},`topAxisEnabled`),Ke=C(function(e){Ee=e},`setDisplayMode`),qe=C(function(){return Ee},`getDisplayMode`),Je=C(function(){return V},`getDateFormat`),Ye=C(function(e){H=e.toLowerCase().split(/[\s,]+/)},`setIncludes`),Xe=C(function(){return H},`getIncludes`),Ze=C(function(e){U=e.toLowerCase().split(/[\s,]+/)},`setExcludes`),Qe=C(function(){return U},`getExcludes`),$e=C(function(){return we},`getLinks`),et=C(function(e){G=e,Te.push(e)},`addSection`),tt=C(function(){return Te},`getSections`),nt=C(function(){let e=yt(),t=0;for(;!e&&t<10;)e=yt(),t++;return W=X,W},`getTasks`),rt=C(function(e,t,n,r){let i=e.format(t.trim()),o=e.format(`YYYY-MM-DD`);return r.includes(i)||r.includes(o)?!1:n.includes(`weekends`)&&(e.isoWeekday()===be[je]||e.isoWeekday()===be[je]+1)||n.includes(e.format(`dddd`).toLowerCase())?!0:n.includes(i)||n.includes(o)},`isInvalidDate`),it=C(function(e){Ae=e},`setWeekday`),at=C(function(){return Ae},`getWeekday`),ot=C(function(e){je=e},`setWeekend`),st=C(function(e,t,n,r){if(!n.length||e.manualEndTime)return;let i;i=e.startTime instanceof Date?(0,B.default)(e.startTime):(0,B.default)(e.startTime,t,!0),i=i.add(1,`d`);let o;o=e.endTime instanceof Date?(0,B.default)(e.endTime):(0,B.default)(e.endTime,t,!0);let[s,h]=ct(i,o,t,n,r);e.endTime=s.toDate(),e.renderEndTime=h},`checkTaskDates`),ct=C(function(e,t,n,r,i){let o=!1,s=null;for(;e<=t;)o||(s=t.toDate()),o=rt(e,n,r,i),o&&(t=t.add(1,`d`)),e=e.add(1,`d`);return[t,s]},`fixTaskDates`),lt=C(function(e,t,n){if(n=n.trim(),C(e=>{let t=e.trim();return t===`x`||t===`X`},`isTimestampFormat`)(t)&&/^\d+$/.test(n))return new Date(Number(n));let r=/^after\s+(?<ids>[\d\w- ]+)/.exec(n);if(r!==null){let e=null;for(let t of r.groups.ids.split(` `)){let n=Z(t);n!==void 0&&(!e||n.endTime>e.endTime)&&(e=n)}if(e)return e.endTime;let t=new Date;return t.setHours(0,0,0,0),t}let i=(0,B.default)(n,t.trim(),!0);if(i.isValid())return i.toDate();{T.debug(`Invalid date:`+n),T.debug(`With date format:`+t.trim());let e=new Date(n);if(e===void 0||isNaN(e.getTime())||e.getFullYear()<-1e4||e.getFullYear()>1e4)throw Error(`Invalid date:`+n);return e}},`getStartDate`),ut=C(function(e){let t=/^(\d+(?:\.\d+)?)([Mdhmswy]|ms)$/.exec(e.trim());return t===null?[NaN,`ms`]:[Number.parseFloat(t[1]),t[2]]},`parseDuration`),dt=C(function(e,t,n,r=!1){n=n.trim();let i=/^until\s+(?<ids>[\d\w- ]+)/.exec(n);if(i!==null){let e=null;for(let t of i.groups.ids.split(` `)){let n=Z(t);n!==void 0&&(!e||n.startTime<e.startTime)&&(e=n)}if(e)return e.startTime;let t=new Date;return t.setHours(0,0,0,0),t}let o=(0,B.default)(n,t.trim(),!0);if(o.isValid())return r&&(o=o.add(1,`d`)),o.toDate();let s=(0,B.default)(e),[h,g]=ut(n);if(!Number.isNaN(h)){let e=s.add(h,g);e.isValid()&&(s=e)}return s.toDate()},`getEndDate`),ft=0,J=C(function(e){return e===void 0?(ft+=1,`task`+ft):e},`parseId`),pt=C(function(e,t){let n;n=t.substr(0,1)===`:`?t.substr(1,t.length):t;let r=n.split(`,`),i={};getTaskTags(r,i,De);for(let e=0;e<r.length;e++)r[e]=r[e].trim();let o=``;switch(r.length){case 1:i.id=J(),i.startTime=e.endTime,o=r[0];break;case 2:i.id=J(),i.startTime=lt(void 0,V,r[0]),o=r[1];break;case 3:i.id=J(r[0]),i.startTime=lt(void 0,V,r[1]),o=r[2];break;default:}return o&&(i.endTime=dt(i.startTime,V,o,q),i.manualEndTime=(0,B.default)(o,`YYYY-MM-DD`,!0).isValid(),st(i,V,U,H)),i},`compileData`),mt=C(function(e,t){let n;n=t.substr(0,1)===`:`?t.substr(1,t.length):t;let r=n.split(`,`),i={};getTaskTags(r,i,De);for(let e=0;e<r.length;e++)r[e]=r[e].trim();switch(r.length){case 1:i.id=J(),i.startTime={type:`prevTaskEnd`,id:e},i.endTime={data:r[0]};break;case 2:i.id=J(),i.startTime={type:`getStartDate`,startData:r[0]},i.endTime={data:r[1]};break;case 3:i.id=J(r[0]),i.startTime={type:`getStartDate`,startData:r[1]},i.endTime={data:r[2]};break;default:}return i},`parseData`),ht,Y,X=[],gt={},_t=C(function(e,t){let n={section:G,type:G,processed:!1,manualEndTime:!1,renderEndTime:null,raw:{data:t},task:e,classes:[]},r=mt(Y,t);n.raw.startTime=r.startTime,n.raw.endTime=r.endTime,n.id=r.id,n.prevTaskId=Y,n.active=r.active,n.done=r.done,n.crit=r.crit,n.milestone=r.milestone,n.vert=r.vert,n.order=Me,Me++;let i=X.push(n);Y=n.id,gt[n.id]=i-1},`addTask`),Z=C(function(e){let t=gt[e];return X[t]},`findTaskById`),vt=C(function(e,t){let n={section:G,type:G,description:e,task:e,classes:[]},r=pt(ht,t);n.startTime=r.startTime,n.endTime=r.endTime,n.id=r.id,n.active=r.active,n.done=r.done,n.crit=r.crit,n.milestone=r.milestone,n.vert=r.vert,ht=n,W.push(n)},`addTaskOrg`),yt=C(function(){let e=C(function(e){let t=X[e],n=``;switch(X[e].raw.startTime.type){case`prevTaskEnd`:t.startTime=Z(t.prevTaskId).endTime;break;case`getStartDate`:n=lt(void 0,V,X[e].raw.startTime.startData),n&&(X[e].startTime=n);break}return X[e].startTime&&(X[e].endTime=dt(X[e].startTime,V,X[e].raw.endTime.data,q),X[e].endTime&&(X[e].processed=!0,X[e].manualEndTime=(0,B.default)(X[e].raw.endTime.data,`YYYY-MM-DD`,!0).isValid(),st(X[e],V,U,H))),X[e].processed},`compileTask`),t=!0;for(let[n,r]of X.entries())e(n),t&&=r.processed;return t},`compileTasks`),bt=C(function(e,t){let n=t;g().securityLevel!==`loose`&&(n=(0,pe.sanitizeUrl)(t)),e.split(`,`).forEach(function(e){Z(e)!==void 0&&(Ct(e,()=>{window.open(n,`_self`)}),we.set(e,n))}),xt(e,`clickable`)},`setLink`),xt=C(function(e,t){e.split(`,`).forEach(function(e){let n=Z(e);n!==void 0&&n.classes.push(t)})},`setClass`),St=C(function(e,t,n){if(g().securityLevel!==`loose`||t===void 0)return;let r=[];if(typeof n==`string`){r=n.split(/,(?=(?:(?:[^"]*"){2})*[^"]*$)/);for(let e=0;e<r.length;e++){let t=r[e].trim();t.startsWith(`"`)&&t.endsWith(`"`)&&(t=t.substr(1,t.length-2)),r[e]=t}}r.length===0&&r.push(e),Z(e)!==void 0&&Ct(e,()=>{O.runFunc(t,...r)})},`setClickFun`),Ct=C(function(e,t){Oe.push(function(){let n=K?`${K}-${e}`:e,r=document.querySelector(`[id="${n}"]`);r!==null&&r.addEventListener(`click`,function(){t()})},function(){let n=K?`${K}-${e}`:e,r=document.querySelector(`[id="${n}-text"]`);r!==null&&r.addEventListener(`click`,function(){t()})})},`pushFun`),wt={getConfig:C(()=>g().gantt,`getConfig`),clear:Ne,setDateFormat:Ve,getDateFormat:Je,enableInclusiveEndDates:He,endDatesAreInclusive:Ue,enableTopAxis:We,topAxisEnabled:Ge,setAxisFormat:Fe,getAxisFormat:Ie,setTickInterval:Le,getTickInterval:Re,setTodayMarker:ze,getTodayMarker:Be,setAccTitle:i,getAccTitle:x,setDiagramTitle:o,getDiagramTitle:r,setDiagramId:Pe,setDisplayMode:Ke,getDisplayMode:qe,setAccDescription:n,getAccDescription:s,addSection:et,getSections:tt,getTasks:nt,addTask:_t,findTaskById:Z,addTaskOrg:vt,setIncludes:Ye,getIncludes:Xe,setExcludes:Ze,getExcludes:Qe,setClickEvent:C(function(e,t,n){e.split(`,`).forEach(function(e){St(e,t,n)}),xt(e,`clickable`)},`setClickEvent`),setLink:bt,getLinks:$e,bindFunctions:C(function(e){Oe.forEach(function(t){t(e)})},`bindFunctions`),parseDuration:ut,isInvalidDate:rt,setWeekday:it,getWeekday:at,setWeekend:ot};function getTaskTags(e,t,n){let r=!0;for(;r;)r=!1,n.forEach(function(n){let i=`^\\s*`+n+`\\s*$`,o=new RegExp(i);e[0].match(o)&&(t[n]=!0,e.shift(1),r=!0)})}C(getTaskTags,`getTaskTags`),B.default.extend(_e.default);var Tt=C(function(){T.debug(`Something is calling, setConf, remove the call`)},`setConf`),Et={monday:A,tuesday:R,wednesday:ee,thursday:M,friday:L,saturday:N,sunday:ae},Dt=C((e,t)=>{let n=[...e].map(()=>-1/0),r=[...e].sort((e,t)=>e.startTime-t.startTime||e.order-t.order),i=0;for(let e of r)for(let r=0;r<n.length;r++)if(e.startTime>=n[r]){n[r]=e.endTime,e.order=r+t,r>i&&(i=r);break}return i},`getMaxIntersections`),Q,Ot=1e4,kt={parser:ye,db:wt,renderer:{setConf:Tt,draw:C(function(e,t,n,r){let i=g().gantt;r.db.setDiagramId(t);let o=g().securityLevel,s;o===`sandbox`&&(s=w(`#i`+t));let h=w(o===`sandbox`?s.nodes()[0].contentDocument.body:`body`),x=o===`sandbox`?s.nodes()[0].contentDocument:document,S=x.getElementById(t);Q=S.parentElement.offsetWidth,Q===void 0&&(Q=1200),i.useWidth!==void 0&&(Q=i.useWidth);let D=r.db.getTasks(),O=[];for(let e of D)O.push(e.type);O=checkUnique(O);let A={},M=2*i.topPadding;if(r.db.getDisplayMode()===`compact`||i.displayMode===`compact`){let e={};for(let t of D)e[t.section]===void 0?e[t.section]=[t]:e[t.section].push(t);let t=0;for(let n of Object.keys(e)){let r=Dt(e[n],t)+1;t+=r,M+=r*(i.barHeight+i.barGap),A[n]=r}}else{M+=D.length*(i.barHeight+i.barGap);for(let e of O)A[e]=D.filter(t=>t.type===e).length}S.setAttribute(`viewBox`,`0 0 `+Q+` `+M);let N=h.select(`[id="${t}"]`),L=I().domain([ie(D,function(e){return e.startTime}),se(D,function(e){return e.endTime})]).rangeRound([0,Q-i.leftPadding-i.rightPadding]);function taskCompare(e,t){let n=e.startTime,r=t.startTime,i=0;return n>r?i=1:n<r&&(i=-1),i}C(taskCompare,`taskCompare`),D.sort(taskCompare),makeGantt(D,Q,M),_(N,M,Q,i.useMaxWidth),N.append(`text`).text(r.db.getDiagramTitle()).attr(`x`,Q/2).attr(`y`,i.titleTopMargin).attr(`class`,`titleText`);function makeGantt(e,t,n){let o=i.barHeight,s=o+i.barGap,h=i.topPadding,g=i.leftPadding,_=E().domain([0,O.length]).range([`#00B9FA`,`#F95002`]).interpolate(oe);drawExcludeDays(s,h,g,t,n,e,r.db.getExcludes(),r.db.getIncludes()),makeGrid(g,h,t,n),drawRects(e,s,h,g,o,_,t,n),vertLabels(s,h,g,o,_),drawToday(g,h,t,n)}C(makeGantt,`makeGantt`);function drawRects(e,n,o,s,h,_,b){e.sort((e,t)=>e.vert===t.vert?0:e.vert?1:-1);let x=[...new Set(e.map(e=>e.order))].map(t=>e.find(e=>e.order===t));N.append(`g`).selectAll(`rect`).data(x).enter().append(`rect`).attr(`x`,0).attr(`y`,function(e,t){return t=e.order,t*n+o-2}).attr(`width`,function(){return b-i.rightPadding/2}).attr(`height`,n).attr(`class`,function(e){for(let[t,n]of O.entries())if(e.type===n)return`section section`+t%i.numberSectionStyles;return`section section0`}).enter();let S=N.append(`g`).selectAll(`rect`).data(e).enter(),C=r.db.getLinks();if(S.append(`rect`).attr(`id`,function(e){return t+`-`+e.id}).attr(`rx`,3).attr(`ry`,3).attr(`x`,function(e){return e.milestone?L(e.startTime)+s+.5*(L(e.endTime)-L(e.startTime))-.5*h:L(e.startTime)+s}).attr(`y`,function(e,t){return t=e.order,e.vert?i.gridLineStartPadding:t*n+o}).attr(`width`,function(e){return e.milestone?h:e.vert?.08*h:L(e.renderEndTime||e.endTime)-L(e.startTime)}).attr(`height`,function(e){return e.vert?D.length*(i.barHeight+i.barGap)+i.barHeight*2:h}).attr(`transform-origin`,function(e,t){return t=e.order,(L(e.startTime)+s+.5*(L(e.endTime)-L(e.startTime))).toString()+`px `+(t*n+o+.5*h).toString()+`px`}).attr(`class`,function(e){let t=``;e.classes.length>0&&(t=e.classes.join(` `));let n=0;for(let[t,r]of O.entries())e.type===r&&(n=t%i.numberSectionStyles);let r=``;return e.active?e.crit?r+=` activeCrit`:r=` active`:e.done?r=e.crit?` doneCrit`:` done`:e.crit&&(r+=` crit`),r.length===0&&(r=` task`),e.milestone&&(r=` milestone `+r),e.vert&&(r=` vert `+r),r+=n,r+=` `+t,`task`+r}),S.append(`text`).attr(`id`,function(e){return t+`-`+e.id+`-text`}).text(function(e){return e.task}).attr(`font-size`,i.fontSize).attr(`x`,function(e){let t=L(e.startTime),n=L(e.renderEndTime||e.endTime);if(e.milestone&&(t+=.5*(L(e.endTime)-L(e.startTime))-.5*h,n=t+h),e.vert)return L(e.startTime)+s;let r=this.getBBox().width;return r>n-t?n+r+1.5*i.leftPadding>b?t+s-5:n+s+5:(n-t)/2+t+s}).attr(`y`,function(e,t){return e.vert?i.gridLineStartPadding+D.length*(i.barHeight+i.barGap)+60:(t=e.order,t*n+i.barHeight/2+(i.fontSize/2-2)+o)}).attr(`text-height`,h).attr(`class`,function(e){let t=L(e.startTime),n=L(e.endTime);e.milestone&&(n=t+h);let r=this.getBBox().width,o=``;e.classes.length>0&&(o=e.classes.join(` `));let s=0;for(let[t,n]of O.entries())e.type===n&&(s=t%i.numberSectionStyles);let g=``;return e.active&&(g=e.crit?`activeCritText`+s:`activeText`+s),e.done?g=e.crit?g+` doneCritText`+s:g+` doneText`+s:e.crit&&(g=g+` critText`+s),e.milestone&&(g+=` milestoneText`),e.vert&&(g+=` vertText`),r>n-t?n+r+1.5*i.leftPadding>b?o+` taskTextOutsideLeft taskTextOutside`+s+` `+g:o+` taskTextOutsideRight taskTextOutside`+s+` `+g+` width-`+r:o+` taskText taskText`+s+` `+g+` width-`+r}),g().securityLevel===`sandbox`){let e;e=w(`#i`+t);let n=e.nodes()[0].contentDocument;S.filter(function(e){return C.has(e.id)}).each(function(e){var r=n.querySelector(`#`+CSS.escape(t+`-`+e.id)),i=n.querySelector(`#`+CSS.escape(t+`-`+e.id+`-text`));let o=r.parentNode;var s=n.createElement(`a`);s.setAttribute(`xlink:href`,C.get(e.id)),s.setAttribute(`target`,`_top`),o.appendChild(s),s.appendChild(r),s.appendChild(i)})}}C(drawRects,`drawRects`);function drawExcludeDays(e,n,o,s,h,g,_,b){if(_.length===0&&b.length===0)return;let x,S;for(let{startTime:e,endTime:t}of g)(x===void 0||e<x)&&(x=e),(S===void 0||t>S)&&(S=t);if(!x||!S)return;if((0,B.default)(S).diff((0,B.default)(x),`year`)>5){T.warn(`The difference between the min and max time is more than 5 years. This will cause performance issues. Skipping drawing exclude days.`);return}let C=r.db.getDateFormat(),w=[],E=null,D=(0,B.default)(x);for(;D.valueOf()<=S;)r.db.isInvalidDate(D,C,_,b)?E?E.end=D:E={start:D,end:D}:E&&=(w.push(E),null),D=D.add(1,`d`);N.append(`g`).selectAll(`rect`).data(w).enter().append(`rect`).attr(`id`,e=>t+`-exclude-`+e.start.format(`YYYY-MM-DD`)).attr(`x`,e=>L(e.start.startOf(`day`))+o).attr(`y`,i.gridLineStartPadding).attr(`width`,e=>L(e.end.endOf(`day`))-L(e.start.startOf(`day`))).attr(`height`,h-n-i.gridLineStartPadding).attr(`transform-origin`,function(t,n){return(L(t.start)+o+.5*(L(t.end)-L(t.start))).toString()+`px `+(n*e+.5*h).toString()+`px`}).attr(`class`,`exclude-range`)}C(drawExcludeDays,`drawExcludeDays`);function getEstimatedTickCount(e,t,n,r){if(n<=0||e>t)return 1/0;let i=t-e,o=B.default.duration({[r??`day`]:n}).asMilliseconds();return o<=0?1/0:Math.ceil(i/o)}C(getEstimatedTickCount,`getEstimatedTickCount`);function makeGrid(e,t,n,o){let s=r.db.getDateFormat(),h=r.db.getAxisFormat(),g;g=h||(s===`D`?`%d`:i.axisFormat??`%Y-%m-%d`);let _=re(L).tickSize(-o+t+i.gridLineStartPadding).tickFormat(j(g)),b=/^([1-9]\d*)(millisecond|second|minute|hour|day|week|month)$/.exec(r.db.getTickInterval()||i.tickInterval);if(b!==null){let e=parseInt(b[1],10);if(isNaN(e)||e<=0)T.warn(`Invalid tick interval value: "${b[1]}". Skipping custom tick interval.`);else{let t=b[2],n=r.db.getWeekday()||i.weekday,o=L.domain(),s=o[0],h=o[1],g=getEstimatedTickCount(s,h,e,t);if(g>Ot)T.warn(`The tick interval "${e}${t}" would generate ${g} ticks, which exceeds the maximum allowed (${Ot}). This may indicate an invalid date or time range. Skipping custom tick interval.`);else switch(t){case`millisecond`:_.ticks(ce.every(e));break;case`second`:_.ticks(ne.every(e));break;case`minute`:_.ticks(k.every(e));break;case`hour`:_.ticks(P.every(e));break;case`day`:_.ticks(z.every(e));break;case`week`:_.ticks(Et[n].every(e));break;case`month`:_.ticks(F.every(e));break}}}if(N.append(`g`).attr(`class`,`grid`).attr(`transform`,`translate(`+e+`, `+(o-50)+`)`).call(_).selectAll(`text`).style(`text-anchor`,`middle`).attr(`fill`,`#000`).attr(`stroke`,`none`).attr(`font-size`,10).attr(`dy`,`1em`),r.db.topAxisEnabled()||i.topAxis){let n=te(L).tickSize(-o+t+i.gridLineStartPadding).tickFormat(j(g));if(b!==null){let e=parseInt(b[1],10);if(isNaN(e)||e<=0)T.warn(`Invalid tick interval value: "${b[1]}". Skipping custom tick interval.`);else{let t=b[2],o=r.db.getWeekday()||i.weekday,s=L.domain(),h=s[0],g=s[1];if(getEstimatedTickCount(h,g,e,t)<=Ot)switch(t){case`millisecond`:n.ticks(ce.every(e));break;case`second`:n.ticks(ne.every(e));break;case`minute`:n.ticks(k.every(e));break;case`hour`:n.ticks(P.every(e));break;case`day`:n.ticks(z.every(e));break;case`week`:n.ticks(Et[o].every(e));break;case`month`:n.ticks(F.every(e));break}}}N.append(`g`).attr(`class`,`grid`).attr(`transform`,`translate(`+e+`, `+t+`)`).call(n).selectAll(`text`).style(`text-anchor`,`middle`).attr(`fill`,`#000`).attr(`stroke`,`none`).attr(`font-size`,10)}}C(makeGrid,`makeGrid`);function vertLabels(e,t){let n=0,r=Object.keys(A).map(e=>[e,A[e]]);N.append(`g`).selectAll(`text`).data(r).enter().append(function(e){let t=e[0].split(b.lineBreakRegex),n=-(t.length-1)/2,r=x.createElementNS(`http://www.w3.org/2000/svg`,`text`);r.setAttribute(`dy`,n+`em`);for(let[e,n]of t.entries()){let t=x.createElementNS(`http://www.w3.org/2000/svg`,`tspan`);t.setAttribute(`alignment-baseline`,`central`),t.setAttribute(`x`,`10`),e>0&&t.setAttribute(`dy`,`1em`),t.textContent=n,r.appendChild(t)}return r}).attr(`x`,10).attr(`y`,function(i,o){if(o>0)for(let s=0;s<o;s++)return n+=r[o-1][1],i[1]*e/2+n*e+t;else return i[1]*e/2+t}).attr(`font-size`,i.sectionFontSize).attr(`class`,function(e){for(let[t,n]of O.entries())if(e[0]===n)return`sectionTitle sectionTitle`+t%i.numberSectionStyles;return`sectionTitle`})}C(vertLabels,`vertLabels`);function drawToday(e,t,n,o){let s=r.db.getTodayMarker();if(s===`off`)return;let h=N.append(`g`).attr(`class`,`today`),g=new Date,_=h.append(`line`);_.attr(`x1`,L(g)+e).attr(`x2`,L(g)+e).attr(`y1`,i.titleTopMargin).attr(`y2`,o-i.titleTopMargin).attr(`class`,`today`),s!==``&&_.attr(`style`,s.replace(/,/g,`;`))}C(drawToday,`drawToday`);function checkUnique(e){let t={},n=[];for(let r=0,i=e.length;r<i;++r)Object.prototype.hasOwnProperty.call(t,e[r])||(t[e[r]]=!0,n.push(e[r]));return n}C(checkUnique,`checkUnique`)},`draw`)},styles:C(e=>`
  .mermaid-main-font {
        font-family: ${e.fontFamily};
  }

  .exclude-range {
    fill: ${e.excludeBkgColor};
  }

  .section {
    stroke: none;
    opacity: 0.2;
  }

  .section0 {
    fill: ${e.sectionBkgColor};
  }

  .section2 {
    fill: ${e.sectionBkgColor2};
  }

  .section1,
  .section3 {
    fill: ${e.altSectionBkgColor};
    opacity: 0.2;
  }

  .sectionTitle0 {
    fill: ${e.titleColor};
  }

  .sectionTitle1 {
    fill: ${e.titleColor};
  }

  .sectionTitle2 {
    fill: ${e.titleColor};
  }

  .sectionTitle3 {
    fill: ${e.titleColor};
  }

  .sectionTitle {
    text-anchor: start;
    font-family: ${e.fontFamily};
  }


  /* Grid and axis */

  .grid .tick {
    stroke: ${e.gridColor};
    opacity: 0.8;
    shape-rendering: crispEdges;
  }

  .grid .tick text {
    font-family: ${e.fontFamily};
    fill: ${e.textColor};
  }

  .grid path {
    stroke-width: 0;
  }


  /* Today line */

  .today {
    fill: none;
    stroke: ${e.todayLineColor};
    stroke-width: 2px;
  }


  /* Task styling */

  /* Default task */

  .task {
    stroke-width: 2;
  }

  .taskText {
    text-anchor: middle;
    font-family: ${e.fontFamily};
  }

  .taskTextOutsideRight {
    fill: ${e.taskTextDarkColor};
    text-anchor: start;
    font-family: ${e.fontFamily};
  }

  .taskTextOutsideLeft {
    fill: ${e.taskTextDarkColor};
    text-anchor: end;
  }


  /* Special case clickable */

  .task.clickable {
    cursor: pointer;
  }

  .taskText.clickable {
    cursor: pointer;
    fill: ${e.taskTextClickableColor} !important;
    font-weight: bold;
  }

  .taskTextOutsideLeft.clickable {
    cursor: pointer;
    fill: ${e.taskTextClickableColor} !important;
    font-weight: bold;
  }

  .taskTextOutsideRight.clickable {
    cursor: pointer;
    fill: ${e.taskTextClickableColor} !important;
    font-weight: bold;
  }


  /* Specific task settings for the sections*/

  .taskText0,
  .taskText1,
  .taskText2,
  .taskText3 {
    fill: ${e.taskTextColor};
  }

  .task0,
  .task1,
  .task2,
  .task3 {
    fill: ${e.taskBkgColor};
    stroke: ${e.taskBorderColor};
  }

  .taskTextOutside0,
  .taskTextOutside2
  {
    fill: ${e.taskTextOutsideColor};
  }

  .taskTextOutside1,
  .taskTextOutside3 {
    fill: ${e.taskTextOutsideColor};
  }


  /* Active task */

  .active0,
  .active1,
  .active2,
  .active3 {
    fill: ${e.activeTaskBkgColor};
    stroke: ${e.activeTaskBorderColor};
  }

  .activeText0,
  .activeText1,
  .activeText2,
  .activeText3 {
    fill: ${e.taskTextDarkColor} !important;
  }


  /* Completed task */

  .done0,
  .done1,
  .done2,
  .done3 {
    stroke: ${e.doneTaskBorderColor};
    fill: ${e.doneTaskBkgColor};
    stroke-width: 2;
  }

  .doneText0,
  .doneText1,
  .doneText2,
  .doneText3 {
    fill: ${e.taskTextDarkColor} !important;
  }

  /* Done task text displayed outside the bar sits against the diagram background,
     not against the done-task bar, so it must use the outside/contrast color. */
  .doneText0.taskTextOutsideLeft,
  .doneText0.taskTextOutsideRight,
  .doneText1.taskTextOutsideLeft,
  .doneText1.taskTextOutsideRight,
  .doneText2.taskTextOutsideLeft,
  .doneText2.taskTextOutsideRight,
  .doneText3.taskTextOutsideLeft,
  .doneText3.taskTextOutsideRight {
    fill: ${e.taskTextOutsideColor} !important;
  }


  /* Tasks on the critical line */

  .crit0,
  .crit1,
  .crit2,
  .crit3 {
    stroke: ${e.critBorderColor};
    fill: ${e.critBkgColor};
    stroke-width: 2;
  }

  .activeCrit0,
  .activeCrit1,
  .activeCrit2,
  .activeCrit3 {
    stroke: ${e.critBorderColor};
    fill: ${e.activeTaskBkgColor};
    stroke-width: 2;
  }

  .doneCrit0,
  .doneCrit1,
  .doneCrit2,
  .doneCrit3 {
    stroke: ${e.critBorderColor};
    fill: ${e.doneTaskBkgColor};
    stroke-width: 2;
    cursor: pointer;
    shape-rendering: crispEdges;
  }

  .milestone {
    transform: rotate(45deg) scale(0.8,0.8);
  }

  .milestoneText {
    font-style: italic;
  }
  .doneCritText0,
  .doneCritText1,
  .doneCritText2,
  .doneCritText3 {
    fill: ${e.taskTextDarkColor} !important;
  }

  /* Done-crit task text outside the bar \u2014 same reasoning as doneText above. */
  .doneCritText0.taskTextOutsideLeft,
  .doneCritText0.taskTextOutsideRight,
  .doneCritText1.taskTextOutsideLeft,
  .doneCritText1.taskTextOutsideRight,
  .doneCritText2.taskTextOutsideLeft,
  .doneCritText2.taskTextOutsideRight,
  .doneCritText3.taskTextOutsideLeft,
  .doneCritText3.taskTextOutsideRight {
    fill: ${e.taskTextOutsideColor} !important;
  }

  .vert {
    stroke: ${e.vertLineColor};
  }

  .vertText {
    font-size: 15px;
    text-anchor: middle;
    fill: ${e.vertLineColor} !important;
  }

  .activeCritText0,
  .activeCritText1,
  .activeCritText2,
  .activeCritText3 {
    fill: ${e.taskTextDarkColor} !important;
  }

  .titleText {
    text-anchor: middle;
    font-size: 18px;
    fill: ${e.titleColor||e.textColor};
    font-family: ${e.fontFamily};
  }
`,`getStyles`)};export{kt as diagram};