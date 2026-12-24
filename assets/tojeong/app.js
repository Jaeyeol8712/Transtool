/* 2027 토정비결 화면·풀이. 계산 근거와 주의는 scripts/calc_tojeong.py. 섀도 DOM 이라 site.css·site.js 가 안쪽을 건드리지 않는다. */
(function(){'use strict';
/* 전통 작괘법. 태세수=중천수 합, 월건수=선천수 합, 일진수=천간 선천수+지지 중천수 */
var LT='116d2,752,ea5,b64a,64b,a9b,9556,56a,b59,5752,752,db25,b25,a4b,b29b,aad,56a,4b69,ba9,fb52,d92,d25,ba4d,956,2b5,95ad,6d4,da9,5d92,e92,cd26,527,a57,b2b6,ada,6d4,6ea9,749,f693,a93,52b,ca5b,96d,b6a,9b54,ba4,b49,5a93,a95,f52b,52d,aad,b56a,db2,da4,7d49,d4a,11a95,a96,556,cab5,ad5,6d2,8ea5,ea5,e4a,6c96,a9b,f556,56a,b59,b752,752,725,964b,a4b,112ab,2ad,56b,cb69,da9,d92,9b25,d25,15a4d,a56,2b6,d5ad,6d4,da9,bd92,e92,d26,6a56,a57,112b6,b5a,6d4,aec9,749,693,9527,52b,a5b,555a,36a,fb55,ba4,b49,ba93,a95,52d,6a5d,aad,135aa,5d2,da5,bd4a,d4a,a95,952d,556,ab5,55aa,6d2,cea5,ea5,e4a'.split(',').map(function(x){return parseInt(x,16)}), Y0=1900, E0=Date.UTC(1900,0,31)/864e5;
var SC=[9,8,7,6,5,9,8,7,6,5], SJ=[9,8,7,6,5,4,9,8,7,6,5,4];            /* 선천수 */
var CC=[11,10,9,8,7,11,10,9,8,7], CJ=[9,11,8,8,11,7,7,11,10,10,11,9];  /* 중천수 */
var DDI=['쥐','소','호랑이','토끼','용','뱀','말','양','원숭이','닭','개','돼지'];
function months(y){var v=LT[y-Y0],lp=v>>13,a=[],i=0;for(var m=1;m<=12;m++){a.push([m,0,v>>i++&1?30:29]);if(lp===m)a.push([m,1,v>>i++&1?30:29]);}return a}
function s2l(y,m,d){var n=Date.UTC(y,m-1,d)/864e5-E0;if(n<0)return null;
 for(var Y=Y0;Y<Y0+LT.length;Y++){var a=months(Y);for(var i=0;i<a.length;i++){if(n<a[i][2])return{y:Y,m:a[i][0],leap:a[i][1],d:n+1};n-=a[i][2]}}return null}
function l2n(y,m,d){var n=E0;for(var Y=Y0;Y<y;Y++)months(Y).forEach(function(a){n+=a[2]});var a=months(y);for(var i=0;i<a.length;i++){if(a[i][0]===m&&!a[i][1])return n+d-1;n+=a[i][2]}}
function gz(n){return((n+17)%60+60)%60}                                 /* 1970-01-01 = 辛巳(17) */
function gua(lu,Y){var age=Y-lu.y+1,yk=((Y-4)%60+60)%60,ts=CC[yk%10]+CJ[yk%12];
 var size=0;months(Y).forEach(function(a){if(a[0]===lu.m&&!a[1])size=a[2]});
 var mc=((yk%5)*2+2+lu.m-1)%10,mj=(lu.m+1)%12,wg=SC[mc]+SJ[mj],d=Math.min(lu.d,size),n=l2n(Y,lu.m,d),k=gz(n),ij=SC[k%10]+CJ[k%12];
 return{age:age,ts:ts,size:size,wg:wg,ij:ij,day:d,short:d!==lu.d,u:(age+ts)%8||8,m:(size+wg)%6||6,l:(d+ij)%3||3,ddi:DDI[((lu.y-4)%12+12)%12]}}
/* 풀이 글: 토정비결 원문이 아니라 어라운드툴이 새로 쓴 글입니다. */
var U = [
 { n:'하늘', h:'天', b:[1,1,1], dir:'북서쪽', key:'새로 시작하는 기운',
   t:'새로 시작하는 기운이 강한 해예요. 오래 미뤄 둔 계획이 있다면 올해가 첫 줄을 쓰기 좋은 때예요. 다만 마음이 앞서 여러 일을 한꺼번에 벌이면 힘이 흩어져요. 가장 하고 싶은 한 가지를 정해 앞줄에 세워 두세요.',
   g:['연초에 올해의 목표를 한 문장으로 적기','먼저 제안하고 먼저 연락하기'], x:['시작만 하고 마무리를 미루기','혼자 다 정하고 나중에 알리기'],
   p:['포항 스페이스워크','/travel-pohang-spacewalk.html','하늘을 걷는 듯한 계단길이에요'] },
 { n:'연못', h:'澤', b:[1,1,0], dir:'서쪽', key:'사람 사이의 기쁨',
   t:'사람 사이에서 기쁜 일이 생기는 해예요. 말 한마디, 밥 한 끼가 뜻밖의 기회로 이어져요. 혼자 애쓰던 일도 이야기를 꺼내면 풀려요. 다만 기분에 맞춰 한 약속은 부담이 되니 웃으며 거절하는 연습도 해 두세요.',
   g:['고마운 마음을 바로 말로 전하기','모임 하나를 꾸준히 이어 가기'], x:['분위기에 휩쓸려 약속하기','남의 비밀을 가볍게 옮기기'],
   p:['경주 동궁과 월지 야경','/travel-gyeongju-wolji-night.html','연못에 비친 밤 풍경이 고와요'] },
 { n:'불', h:'火', b:[1,0,1], dir:'남쪽', key:'드러나고 인정받음',
   t:'그동안 해 온 일이 밖으로 드러나는 해예요. 정미년의 불기운과 만나 이름이 알려지고 칭찬받을 자리가 늘어요. 빛이 밝으면 그림자도 또렷해져요. 잘 보이는 것만큼 약속과 서류를 꼼꼼히 챙기면 오래 빛나요.',
   g:['내가 한 일을 기록해 보여 주기','발표·지원 기회를 피하지 않기'], x:['욱하는 마음에 답장 보내기','보여 주기 위해 무리하게 쓰기'],
   p:['제주 성산일출봉','/travel-jeju-seongsan.html','떠오르는 해를 정면으로 만나요'] },
 { n:'우레', h:'雷', b:[0,0,1], dir:'동쪽', key:'갑작스러운 변화',
   t:'변화가 소리 없이 다가와 갑자기 문을 두드리는 해예요. 자리·일·생활 방식이 바뀔 수 있지만 놀랄 일만은 아니에요. 겨울잠을 깨우는 봄 천둥처럼 움직이라는 신호예요. 여유 시간과 여윳돈을 조금 남겨 두면 변화가 기회가 돼요.',
   g:['갑자기 온 제안도 하루는 생각하기','비상금과 여유 일정을 남겨 두기'], x:['놀란 마음에 바로 결정하기','익숙하다는 이유로 버티기'],
   p:['포항 호미곶','/travel-pohang-homigot.html','동쪽 끝에서 새 기운을 받아요'] },
 { n:'바람', h:'風', b:[0,1,1], dir:'남동쪽', key:'꾸준히 넓어짐',
   t:'바람이 스며들듯 조금씩 넓어지는 해예요. 눈에 띄는 한 방은 적어도 지나고 보면 가장 멀리 와 있어요. 새 사람, 새 동네, 새 배움과 잘 맞아요. 귀가 얇아지기 쉬우니 중심이 되는 기준 하나는 꼭 붙들고 가세요.',
   g:['매일 20분씩 같은 일을 이어 가기','새로운 동네와 사람을 만나기'], x:['남의 말에 계획을 자주 바꾸기','결과가 늦다고 중간에 그만두기'],
   p:['제주 협재해수욕장','/travel-jeju-hyeopjae.html','바닷바람을 맞으며 걷기 좋아요'] },
 { n:'물', h:'水', b:[0,1,0], dir:'북쪽', key:'고비 뒤 단단해짐',
   t:'굽이를 지나며 단단해지는 해예요. 물길이 바위를 만나면 돌아가듯, 막히는 일은 방향을 바꾸면 흘러가요. 상반기에 서두르지 않으면 하반기가 한결 편해요. 혼자 삼키지 말고 믿는 사람에게 털어놓는 것이 가장 빠른 길이에요.',
   g:['큰일을 작은 일 셋으로 나누기','믿는 사람에게 먼저 상의하기'], x:['불안해서 급하게 돈을 옮기기','힘든 일을 혼자 참기'],
   p:['아산 온양온천','/travel-asan-onyang-oncheon.html','따뜻한 물에 몸을 녹여요'] },
 { n:'산', h:'山', b:[1,0,0], dir:'북동쪽', key:'멈추고 다짐',
   t:'멈추고 다지는 해예요. 더 벌이기보다 가진 것을 정리할수록 길이 또렷하게 보여요. 산은 움직이지 않지만 그 안에서는 나무가 자라요. 겉으로 조용해 보여도 실력과 신뢰가 쌓이는 때이니 조급해하지 마세요.',
   g:['안 쓰는 물건·구독·약속 정리하기','한 가지 실력을 깊게 파기'], x:['남과 속도를 비교하기','정리하기 전에 새로 벌이기'],
   p:['제주 한라산 영실','/travel-jeju-hallasan-yeongsil.html','천천히 오르며 숨을 골라요'] },
 { n:'땅', h:'地', b:[0,0,0], dir:'남서쪽', key:'받쳐 주는 힘',
   t:'받쳐 주는 힘이 큰 해예요. 내가 심은 것이 자라고, 도운 만큼 도움이 돌아와요. 앞에 나서기보다 뒤에서 판을 다지는 역할이 빛나요. 다만 남의 짐까지 모두 지면 지치니 내 몫과 남의 몫을 나누어 두세요.',
   g:['가족·동료의 일을 하나 거들기','집과 생활의 기본을 튼튼히 하기'], x:['부탁을 다 들어주다 지치기','좋은 게 좋다며 기록을 안 남기기'],
   p:['보성 녹차밭 여행','/travel-boseong.html','넓은 밭 사이를 느긋하게 걸어요'] }
];
var T = [ /* [상괘][중괘] = 제목, 뜻 */
 [['새벽 문을 여니 별이 길을 비춰요','시작이 빠를수록 길이 또렷해져요.'],['높이 난 새가 먼 들판을 봐요','눈앞보다 한 해 뒤를 보고 고르면 후회가 적어요.'],['구름이 걷히고 봉우리가 보여요','헷갈리던 일의 답이 하나씩 드러나요.'],['빈 하늘에 첫 연을 띄워요','처음 해 보는 일에서 재미와 소질을 찾아요.'],['먼 북소리에 걸음이 빨라져요','멀리서 온 소식이 새 길을 열어요.'],['하늘 높은 날 곳간을 고쳐요','잘될 때 뒤를 다져 두면 오래가요.']],
 [['잔잔한 못에 달이 내려앉아요','마음이 편해야 좋은 사람이 머물러요.'],['징검다리 건너 벗을 만나요','오랜 인연이 새 일을 물어다 줘요.'],['못가에 앉아 노래를 나눠요','즐기며 한 일이 뜻밖의 결과를 내요.'],['물고기 떼가 못으로 모여요','사람이 모이는 자리에 기회가 있어요.'],['연꽃이 진흙을 딛고 피어요','애쓴 일이 고운 이름으로 남아요.'],['맑은 못에 돌 하나를 던져요','먼저 건넨 말이 멀리까지 번져요.']],
 [['등불을 드니 골목이 환해져요','내가 나서면 주변까지 밝아져요.'],['화로에 둘러앉아 이야기꽃이 펴요','따뜻한 자리가 좋은 제안을 불러요.'],['해가 떠서 창마다 비쳐요','숨은 노력을 알아보는 사람이 나타나요.'],['불씨를 아껴 긴 밤을 나요','힘을 나누어 쓰면 끝까지 밝아요.'],['대장간 불에 쇠가 단단해져요','힘든 연습이 내 무기가 돼요.'],['노을이 들판을 붉게 물들여요','한 해의 끝이 시작보다 아름다워요.']],
 [['봄 천둥에 씨앗이 눈을 떠요','멈춰 있던 일이 갑자기 움직여요.'],['소나기 뒤에 땅이 굳어요','놀란 일이 오히려 자리를 잡아 줘요.'],['우레가 지나고 무지개가 떠요','변화 끝에 반가운 소식이 와요.'],['말이 새 길로 달려 나가요','낯선 방향이 생각보다 잘 맞아요.'],['북을 치니 사람이 모여요','목소리를 내면 함께할 사람이 생겨요.'],['마른 가지에 새순이 터져요','포기했던 일에 다시 물이 올라요.']],
 [['바람이 돛을 천천히 밀어요','느려도 방향이 맞으면 도착해요.'],['꽃씨가 담을 넘어 퍼져요','작은 솜씨가 멀리까지 알려져요.'],['대숲이 흔들려도 뿌리는 깊어요','흔들려도 넘어지지 않는 힘이 있어요.'],['풍경 소리에 손님이 찾아와요','조용히 기다린 만큼 귀한 사람이 와요.'],['바람 따라 배가 새 항구에 닿아요','옮기고 배우는 일에 운이 따라요.'],['산들바람에 빨래가 잘 말라요','평범한 하루가 가장 큰 복이에요.']],
 [['시냇물이 돌을 돌아 흘러요','막히면 돌아가는 길이 더 빨라요.'],['깊은 우물에서 단물을 길어요','오래 판 일에서 보람이 나와요.'],['안개 속에 나루터가 보여요','답답함 끝에 건널 길이 열려요.'],['비 온 뒤 논에 물이 가득해요','힘든 때를 지나 살림이 넉넉해져요.'],['얼음 아래로 봄물이 흘러요','보이지 않는 곳에서 일이 풀리고 있어요.'],['강물이 모여 바다로 가요','작은 노력이 모여 큰 결과가 돼요.']],
 [['산마루에서 숨을 고르며 쉬어요','쉬어 가는 만큼 멀리 갈 수 있어요.'],['바위틈 소나무가 푸르러요','버틴 시간이 나를 증명해 줘요.'],['산길에서 옛 약초꾼을 만나요','경험 많은 사람의 한마디가 큰 도움이에요.'],['돌을 쌓아 작은 탑을 올려요','하루 하나씩 한 일이 눈에 보여요.'],['산 그림자가 마을을 지켜요','조용히 지킨 약속이 믿음이 돼요.'],['겨울 산에 매화가 먼저 펴요','남보다 늦은 줄 알았는데 가장 먼저 피어요.']],
 [['밭을 갈아 봄비를 기다려요','준비한 사람에게 비가 와요.'],['너른 들에 곡식이 익어요','심은 만큼 정직하게 거두어요.'],['흙담 아래 볕이 따뜻해요','가까운 곳에 행복의 답이 있어요.'],['곳간 문을 열어 이웃과 나눠요','베푼 것이 더 크게 돌아와요.'],['언 땅이 풀리고 길이 나요','굳었던 사이와 일이 부드러워져요.'],['저녁 들판에 소가 돌아와요','잃은 줄 알았던 것이 제자리로 와요.']]
];
var L = ['운은 연초부터 힘이 실려요. 봄까지 큰 틀을 정하고 여름부터는 다듬는 순서가 좋아요.','운은 한 해의 가운데에서 가장 밝아져요. 봄에는 준비하고 여름에 한 번 크게 움직여 보세요.','운은 뒤로 갈수록 커져요. 상반기 성적표에 실망하지 말고 가을과 겨울을 기대하세요.'];
/* 분야별: [높음 3, 보통 3, 살핌 3] */
var C = [
 { n:'재물', v:[
  ['들어오는 길이 넓어지는 해예요. 늘어난 만큼 먼저 떼어 저축하면 연말에 웃어요.','그동안 뿌려 둔 일에서 수입이 생겨요. 작은 부수입도 가볍게 여기지 마세요.','돈의 흐름이 좋아 오래 바라던 것을 살 수 있어요. 사기 전에 세 곳만 비교해 보세요.'],
  ['들어오고 나가는 돈이 비슷해요. 자동이체 날짜만 바꿔도 숨통이 트여요.','큰돈보다 꾸준한 돈이 맞는 해예요. 자동 저축을 조금만 늘려 보세요.','쓸 곳이 분명하면 돈이 새지 않아요. 달마다 쓸 돈을 봉투처럼 나눠 보세요.'],
  ['새는 돈을 막는 것이 먼저예요. 안 쓰는 정기 결제부터 정리하세요.','빌려주고 빌리는 일은 문서로 남기세요. 마음만 믿으면 서운한 일이 생겨요.','큰 지출은 사흘 뒤에 다시 보세요. 그때도 필요하면 사도 늦지 않아요.']]},
 { n:'일·공부', v:[
  ['맡는 몫이 커지고 이름이 불려요. 한 일을 기록해 두면 평가로 돌아와요.','배운 것이 바로 쓰이는 해예요. 시험이나 자격증 도전에 힘이 붙어요.','자리를 옮기거나 새 일을 맡기 좋아요. 조건은 글로 확인하고 움직이세요.'],
  ['속도는 보통이어도 방향은 맞아요. 하루 한 가지씩 끝내는 습관이 힘이 돼요.','함께하는 일에서 성과가 나요. 잘하는 것을 나누어 맡아 보세요.','익숙한 일 속에 새로운 재미가 숨어 있어요. 방법을 하나만 바꿔 보세요.'],
  ['할 일이 겹쳐 지치기 쉬워요. 급한 일보다 중요한 일을 앞에 두세요.','작은 실수가 눈에 띄는 해예요. 보내기 전에 한 번 더 읽어 보세요.','결과가 늦게 나와요. 비교를 멈추고 기본기를 다지면 뒤에 힘이 돼요.']]},
 { n:'사랑', v:[
  ['마음이 통하는 사람이 가까이 있어요. 혼자라면 소개와 모임을 반기고, 함께라면 여행을 계획해 보세요.','표현할수록 깊어지는 해예요. 고맙다는 말을 아끼지 마세요.','설레는 만남이 생기거나 다음 단계로 나아가기 좋아요. 천천히 속도를 맞추세요.'],
  ['잔잔하고 편안한 흐름이에요. 새로운 취미를 함께하면 활기가 돌아요.','기대를 말로 하면 오해가 줄어요. 알아주길 기다리지 말고 먼저 말해 보세요.','혼자만의 시간도 소중한 해예요. 나를 돌보면 좋은 인연이 자연스럽게 와요.'],
  ['말투 하나에 마음이 상하기 쉬워요. 피곤한 날의 긴 대화는 다음 날로 미루세요.','조급하면 사람을 놓쳐요. 석 달은 천천히 알아 가세요.','지난 일을 자꾸 꺼내면 제자리예요. 앞으로 하고 싶은 일을 이야기해 보세요.']]},
 { n:'사람', v:[
  ['도와주는 사람이 여럿인 해예요. 부탁할 때는 무엇이 필요한지 또렷하게 말하세요.','오래된 친구가 반가운 소식을 가져와요. 새해 인사를 먼저 건네 보세요.','모임에서 중심이 되기 쉬워요. 듣는 시간을 늘리면 믿음까지 얻어요.'],
  ['넓은 만남보다 깊은 만남이 맞아요. 편한 사람 셋이면 충분해요.','가족과 밥 먹는 시간이 힘이 돼요. 달마다 날을 정해 두세요.','새 사람과 옛 사람이 섞이는 해예요. 이름과 약속을 메모해 두면 좋아요.'],
  ['말이 돌고 돌아 커질 수 있어요. 없는 사람 이야기는 줄이세요.','남의 다툼에 끼면 손해예요. 듣기만 하고 판단은 미루세요.','서운함이 쌓이기 전에 짧게 말하세요. 참는 것이 늘 답은 아니에요.']]},
 { n:'생활 리듬', v:[
  ['몸이 가볍고 움직이고 싶은 해예요. 새 운동을 시작하면 오래 이어져요.','잠과 식사가 자리를 잡아요. 아침 햇볕 산책을 더해 보세요.','활기가 넘쳐요. 여행이나 나들이를 계절마다 하나씩 넣어 보세요.'],
  ['무리만 안 하면 고른 한 해예요. 일주일에 하루는 비워 두세요.','오래 앉아 있는 날이 많아져요. 한 시간마다 일어나 어깨를 펴 보세요.','바쁠수록 끼니를 챙기세요. 제때 먹는 밥이 하루를 붙잡아 줘요.'],
  ['쉬는 날을 먼저 적어 두세요. 일정이 몰리면 쉽게 지쳐요.','늦은 밤 화면을 줄여 보세요. 잠드는 시간만 지켜도 하루가 달라져요.','미뤄 둔 검진이 있다면 올해 예약하세요. 마음이 놓이면 일도 잘돼요.']]}
];
/* 달별: 좋은 달 12, 보통 달 12, 살피는 달 12 */
var M = [[
 ['반가운 소식이 문을 두드려요','기다리던 답이 올 수 있어요. 전화와 메일을 놓치지 마세요.'],['손대는 일마다 술술 풀려요','미룬 일 하나를 이달에 끝내 보세요.'],['귀한 사람을 만나요','처음 가는 자리에서 좋은 인연이 생겨요.'],['주머니에 볕이 들어요','뜻밖의 수입이나 할인을 만나요. 절반은 남겨 두세요.'],['웃음이 담장을 넘어요','집안에 즐거운 일이 있어요. 함께 사진을 남겨 두세요.'],['칭찬이 꽃처럼 피어요','한 일을 알아주는 사람이 있어요. 다음 계획도 말해 보세요.'],['먼 길이 즐거워요','여행과 이동에 운이 따라요. 가고 싶던 곳을 예약해 보세요.'],['새 문이 열려요','지원·신청·등록을 하기 좋아요. 마감 날짜만 확인하세요.'],['뿌린 씨가 싹을 틔워요','지난 노력이 숫자로 보여요. 같은 방법을 이어 가세요.'],['배움에 불이 붙어요','머리에 쏙쏙 들어와요. 책 한 권이나 강의 하나를 끝내 보세요.'],['잃은 것이 돌아와요','끊겼던 연락이나 잊은 물건을 다시 만나요.'],['달빛이 길을 밝혀요','고민의 답이 보여요. 마음이 끌리는 쪽을 골라 보세요.']
],[
 ['잔잔한 물 위를 저어 가요','큰일은 없어도 마음이 편한 달이에요.'],['밭을 고르게 갈아요','준비하는 시간이 곧 실력이에요. 할 일을 순서대로 적어 보세요.'],['차 한 잔이 쉼이 돼요','약속을 하나 줄이면 하루가 길어져요.'],['묵은 서랍을 정리해요','비우면 새것이 들어올 자리가 생겨요.'],['나란히 걷는 달이에요','혼자보다 둘이 하면 빨라요. 도움을 청해 보세요.'],['저울을 바르게 맞춰요','일과 쉼의 무게를 비슷하게 두세요.'],['씨앗을 골라 담아요','하고 싶은 일 셋 가운데 하나만 고르세요.'],['익은 길을 걸어요','늘 하던 방식이 가장 잘 통해요.'],['작은 불을 지켜요','매일 하는 작은 습관을 끊지 마세요.'],['편지를 쓰기 좋아요','마음에 있던 사람에게 안부를 전해 보세요.'],['장독을 살펴요','생활비와 집안 물건을 점검하기 좋아요.'],['창을 열어 바람을 들여요','자리나 방 배치를 바꾸면 기분이 새로워져요.']
],[
 ['우산을 챙기는 달이에요','계획이 바뀔 수 있어요. 여유 시간을 두고 움직이세요.'],['말에 살이 붙어요','짧게 말할수록 좋아요. 답장은 한 번 더 읽고 보내세요.'],['지갑 끈을 여며요','충동구매가 늘기 쉬워요. 장바구니에 하루만 담아 두세요.'],['돌부리를 살펴요','서두르다 놓치기 쉬워요. 날짜와 시간을 다시 확인하세요.'],['촛불을 가려 바람을 피해요','힘을 아끼는 달이에요. 새 일은 다음 달로 미뤄도 돼요.'],['구름이 해를 잠깐 가려요','답답해도 오래가지 않아요. 할 수 있는 일부터 하세요.'],['문단속을 해요','서명과 계약은 끝까지 읽고 하세요.'],['짐을 반으로 나눠요','부탁을 다 들어주면 지쳐요. 하나는 거절해도 괜찮아요.'],['물살이 잠시 빨라져요','일이 몰려요. 급한 순서보다 중요한 순서로 하세요.'],['그늘에서 쉬어 가요','잠이 보약이에요. 일찍 자는 날을 정해 두세요.'],['나침반을 다시 봐요','남의 말에 흔들리기 쉬워요. 처음 세운 계획을 꺼내 보세요.'],['매듭을 천천히 풀어요','다툼은 이기기보다 멈추는 쪽이 이득이에요.']
]];
var ITEM=['작은 수첩','따뜻한 머플러','초록 화분','오래 신은 운동화','동전 지갑','향긋한 차'], TIME=['오전 7~9시','점심 무렵','해 질 녘'];
/* ---------- 그림 도구: 일월오봉도(조선 궁중 병풍)의 해·달·봉우리·소나무·물결에서 따온 무늬 ---------- */
var P2=Math.PI*2,RN=function(n){var v=Math.sin(n*127.1+11.7)*43758.5453;return v-Math.floor(v)};
function lg(c,x0,y0,x1,y1,s){var g=c.createLinearGradient(x0,y0,x1,y1);s.forEach(function(q,i){typeof q==='string'?g.addColorStop(i/(s.length-1),q):g.addColorStop(q[0],q[1])});return g}
function glow(c,x,y,r,col,a){var g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,'rgba('+col+','+a+')');g.addColorStop(.35,'rgba('+col+','+a*.42+')');g.addColorStop(1,'rgba('+col+',0)');c.fillStyle=g;c.fillRect(x-r,y-r,r*2,r*2)}
function sky(c,w,h,s){c.fillStyle=lg(c,0,0,0,h,s||[[0,'#060B22'],[.45,'#10245F'],[.8,'#2B50C4'],[1,'#7E9BFF']]);c.fillRect(0,0,w,h)}
function starry(c,w,h,n,t){for(var i=0;i<n;i++){var x=RN(i)*w,y=RN(i+90)*RN(i+40)*h,r=.5+RN(i+7)*1.1;c.globalAlpha=(.35+.65*Math.abs(Math.sin(t*.7+i*1.7)))*(1-y/h*.7);c.fillStyle='#fff';c.beginPath();c.arc(x,y,r,0,P2);c.fill();if(i%13===0){c.globalAlpha*=.7;c.fillRect(x-r*4,y-.4,r*8,.8);c.fillRect(x-.4,y-r*4,.8,r*8)}}c.globalAlpha=1}
function sunD(c,x,y,r){glow(c,x,y,r*3.6,'255,104,32',.75);c.fillStyle=lg(c,x,y-r,x,y+r,['#FF4D00','#FF7A2E','#FFB27F']);c.beginPath();c.arc(x,y,r,0,P2);c.fill();c.strokeStyle='rgba(255,225,205,.55)';c.lineWidth=1.4;c.beginPath();c.arc(x,y,r*1.13,0,P2);c.stroke()}
function moonD(c,x,y,r){glow(c,x,y,r*3.4,'190,208,255',.6);c.fillStyle=lg(c,x-r,y-r,x+r,y+r,['#FFFFFF','#E6ECFF','#B5C6FF']);c.beginPath();c.arc(x,y,r,0,P2);c.fill();c.fillStyle='rgba(120,150,235,.22)';[[-.3,-.2,.22],[.25,.15,.3],[-.15,.45,.14],[.4,-.35,.12]].forEach(function(m){c.beginPath();c.arc(x+m[0]*r,y+m[1]*r,m[2]*r,0,P2);c.fill()})}
/* 봉우리 */
function peakPath(c,x,b,w,h){c.beginPath();c.moveTo(x-w/2,b);c.bezierCurveTo(x-w*.4,b-h*.3,x-w*.3,b-h*.98,x,b-h);c.bezierCurveTo(x+w*.3,b-h*.98,x+w*.4,b-h*.3,x+w/2,b)}
function peak(c,x,b,w,h,col,lit){c.save();peakPath(c,x,b,w,h);c.fillStyle=lg(c,0,b-h,0,b,col);c.fill();c.clip();
 var g=c.createLinearGradient(x-w/2,0,x+w/2,0);g.addColorStop(lit>0?0:1,'rgba(6,11,34,.5)');g.addColorStop(.55,'rgba(6,11,34,0)');g.addColorStop(lit>0?1:0,lit>0?'rgba(255,120,50,.34)':'rgba(190,208,255,.3)');c.fillStyle=g;c.fillRect(x-w,b-h,w*2,h);
 c.lineWidth=1.3;for(var i=1;i<6;i++){c.strokeStyle='rgba(205,219,255,'+(.42-i*.06)+')';peakPath(c,x,b+h*.05*i,w*(1-i*.15),h*(1-i*.115));c.stroke()}
 c.fillStyle='rgba(190,210,255,.55)';for(i=0;i<16;i++){var a=(i/15-.5)*2,px_=x+a*w*.36,py=b-h*(1-Math.pow(Math.abs(a),2.2)*.72)+h*(.05+RN(i+x)*.1);c.beginPath();c.ellipse(px_,py,w*.022,w*.012,a,0,P2);c.fill()}
 var m=c.createLinearGradient(0,b-h*.42,0,b);m.addColorStop(0,'rgba(140,168,255,0)');m.addColorStop(1,'rgba(170,192,255,.5)');c.fillStyle=m;c.fillRect(x-w,b-h*.42,w*2,h*.42);c.restore();
 peakPath(c,x,b,w,h);c.strokeStyle=lit>0?'rgba(255,196,160,.55)':'rgba(205,219,255,.55)';c.lineWidth=1.5;c.stroke()}
/* 구름 */
function cloud(c,x,y,s,a,cols){c.save();c.translate(x,y);c.scale(s,s);c.globalAlpha=a;cols=cols||['#FFFFFF','#C9D7FF','#7F9CFA'];c.fillStyle=lg(c,0,-46,0,14,cols);
 c.beginPath();c.moveTo(-118,8);c.quadraticCurveTo(-74,-7,-58,-6);c.arc(-40,-13,19,2.7,5.1);c.arc(-8,-24,25,3.5,5.7);c.arc(25,-14,20,4.3,.2);c.quadraticCurveTo(70,-6,122,5);c.quadraticCurveTo(66,13,30,11);c.lineTo(-52,12);c.quadraticCurveTo(-82,12,-118,8);c.fill();
 c.strokeStyle='rgba(29,78,216,.5)';c.lineWidth=2;c.lineCap='round';[[-40,-13,12],[-8,-22,17],[25,-13,13]].forEach(function(q){c.beginPath();for(var k=0;k<=22;k++){var th=3.3+k*.36,rr=q[2]*(1-k/27);c.lineTo(q[0]+Math.cos(th)*rr,q[1]+Math.sin(th)*rr)}c.stroke()});c.restore()}
/* 소나무 */
function pine(c,x,y,s,f){c.save();c.translate(x,y);c.scale(s*(f||1),s);c.lineCap='round';c.lineJoin='round';
 [[9,'#0A1330'],[4.5,'#C24A12']].forEach(function(q,i){c.strokeStyle=q[1];c.lineWidth=q[0];c.beginPath();c.moveTo(0,4);c.bezierCurveTo(-10,-26,14,-44,3,-74);c.stroke();c.lineWidth=q[0]*.6;c.beginPath();c.moveTo(2,-40);c.quadraticCurveTo(20,-46,32,-56);c.moveTo(6,-58);c.quadraticCurveTo(-10,-62,-24,-74);c.stroke()});
 [[34,-58,26],[-27,-77,25],[4,-92,30],[14,-74,20]].forEach(function(q){c.fillStyle=lg(c,0,q[1]-q[2]*.7,0,q[1]+4,['#5E86FF','#2350D8','#10286B']);c.beginPath();c.moveTo(q[0]-q[2],q[1]+3);for(var i=0;i<5;i++){var a0=q[0]-q[2]+i*q[2]*.4;c.quadraticCurveTo(a0+q[2]*.2,q[1]-q[2]*(i===2?.95:i%2?.85:.6),a0+q[2]*.4,q[1]-q[2]*(i<2?.3:i<4?.25:-.12))}c.quadraticCurveTo(q[0],q[1]+8,q[0]-q[2],q[1]+3);c.fill();
  c.strokeStyle='rgba(205,219,255,.55)';c.lineWidth=1;for(i=-4;i<5;i++){c.beginPath();c.moveTo(q[0]+i*q[2]*.16,q[1]+1);c.lineTo(q[0]+i*q[2]*.21,q[1]-q[2]*.42);c.stroke()}});c.restore()}
/* 물결무늬 */
function waves(c,w,y,rows,r,t,dark){for(var j=0;j<rows;j++){var yy=y+j*r*.62,off=j%2?r:0,k=j/(rows-1||1);for(var x=-r*2+off+Math.sin(t*.7+j)*5;x<w+r*2;x+=r*2){var by=yy+Math.sin(t*1.3+x/70+j*.9)*3.5;
  c.fillStyle=lg(c,0,by-r,0,by+r*.5,dark?['#2A55D6','#0F2260']:['#5C86FF','#1B45BD']);c.beginPath();c.arc(x,by,r,Math.PI,0);c.lineTo(x+r,by+r);c.lineTo(x-r,by+r);c.fill();c.lineWidth=1.6;for(var i=0;i<4;i++){c.strokeStyle=i?'rgba(220,230,255,'+(.62-i*.12)+')':'rgba(255,255,255,.95)';c.beginPath();c.arc(x,by,r*(.96-i*.23),Math.PI,0);c.stroke()}}}}
/* 물보라 */
function foam(c,w,y,t){c.fillStyle='#fff';for(var i=0;i<9;i++){var x=(i+.5)*w/9+RN(i)*20,b=y+Math.sin(t*1.5+i)*4;[[0,0,8],[10,3,6],[-10,4,5],[4,-9,4]].forEach(function(q){c.globalAlpha=.9;c.beginPath();c.arc(x+q[0],b+q[1],q[2],0,P2);c.fill()})}c.globalAlpha=1}
/* 풍등 */
function lamp(c,x,y,s,a,t){c.save();c.translate(x,y);c.rotate(Math.sin(t+x)*.07);c.scale(s,s);c.globalAlpha=a;glow(c,0,2,42,'255,120,45',.6);
 c.fillStyle=lg(c,0,-15,0,14,['#FF5A0A','#FF9450','#FFE3CC']);c.beginPath();c.moveTo(-9,13);c.quadraticCurveTo(-15,-4,-10,-12);c.quadraticCurveTo(0,-19,10,-12);c.quadraticCurveTo(15,-4,9,13);c.closePath();c.fill();
 c.strokeStyle='rgba(150,45,0,.4)';c.lineWidth=1;c.beginPath();c.moveTo(-3,13);c.quadraticCurveTo(-5,-4,-3,-15);c.moveTo(3,13);c.quadraticCurveTo(5,-4,3,-15);c.stroke();c.fillStyle='#fff';c.beginPath();c.ellipse(0,11,3,4,0,0,P2);c.fill();c.restore()}
/* 학 */
function crane(c,x,y,s,t){var f=Math.sin(t*3.2),wy=-24*f;c.save();c.translate(x,y+f*2);c.scale(s,s);c.lineCap='round';
 c.strokeStyle='#0D1B3E';c.lineWidth=2;c.beginPath();c.moveTo(-24,2);c.lineTo(-54,6);c.moveTo(-22,4);c.lineTo(-52,10);c.stroke();
 c.fillStyle='#C9D7FF';c.beginPath();c.moveTo(6,-2);c.quadraticCurveTo(4,wy*.8-8,-20,wy*1.5-5);c.quadraticCurveTo(-22,wy*.5,-16,2);c.fill();
 c.fillStyle='#fff';c.beginPath();c.ellipse(-6,1,22,7,-.06,0,P2);c.fill();
 c.strokeStyle='#fff';c.lineWidth=5;c.beginPath();c.moveTo(10,-1);c.bezierCurveTo(26,-4,26,-14,42,-13);c.stroke();c.strokeStyle='#0D1B3E';c.lineWidth=2.4;c.beginPath();c.moveTo(24,-5);c.quadraticCurveTo(30,-12,38,-12);c.stroke();
 c.fillStyle='#fff';c.beginPath();c.arc(42,-13,4,0,P2);c.fill();c.fillStyle='#FF5500';c.beginPath();c.arc(42,-15.6,2.6,0,P2);c.fill();c.strokeStyle='#FFB27F';c.lineWidth=2;c.beginPath();c.moveTo(46,-13);c.lineTo(58,-11);c.stroke();
 c.fillStyle='#fff';c.beginPath();c.moveTo(12,-1);c.quadraticCurveTo(10,wy-6,-10,wy*2-6);c.quadraticCurveTo(-24,wy*1.4,-20,2);c.closePath();c.fill();c.fillStyle='#0D1B3E';c.beginPath();c.moveTo(-10,wy*2-6);c.quadraticCurveTo(-24,wy*1.4,-20,2);c.quadraticCurveTo(-15,wy,-10,wy*2-6);c.fill();c.restore()}
/* 연꽃 */
function lotus(c,x,y,s,t,o){c.save();c.translate(x,y+Math.sin(t*1.1+x)*1.5);c.scale(s,s);o=o===undefined?1:o;glow(c,0,-14,48,'255,150,95',.35);
 function pet(a,l,w,c1,c2){c.save();c.rotate(a*o);c.fillStyle=lg(c,0,0,0,-l,[c1,c2]);c.beginPath();c.moveTo(0,0);c.bezierCurveTo(-w,-l*.35,-w*.75,-l*.8,0,-l);c.bezierCurveTo(w*.75,-l*.8,w,-l*.35,0,0);c.fill();c.strokeStyle='rgba(255,255,255,.55)';c.lineWidth=.9;c.stroke();c.restore()}
 [-1.15,1.15,-.75,.75].forEach(function(a){pet(a,38,12,'#FFD9C2','#FF5E10')});[-.38,.38].forEach(function(a){pet(a,42,13,'#FFE9DD','#FF7A33')});pet(0,43,13,'#FFF6F0','#FF9A60');[-1.4,1.4].forEach(function(a){pet(a,30,9,'#FFE9DD','#FF8A4D')});pet(-.2,30,11,'#FFFFFF','#FFC3A0');pet(.24,29,11,'#FFFFFF','#FFC3A0');c.restore()}
function pad(c,x,y,rx){c.fillStyle=lg(c,0,y-rx*.3,0,y+rx*.3,['#4C78FF','#163A9E']);c.beginPath();c.moveTo(x,y);c.ellipse(x,y,rx,rx*.3,0,.35,P2-.1);c.fill();c.strokeStyle='rgba(205,219,255,.5)';c.lineWidth=1;c.stroke();for(var i=0;i<8;i++){var a=.6+i*.72;c.beginPath();c.moveTo(x,y);c.lineTo(x+Math.cos(a)*rx*.88,y+Math.sin(a)*rx*.26);c.stroke()}}
/* 양: 복슬한 털, 말린 뿔, 방울 */
function sheep(c,x,y,s,t,walk){c.save();c.translate(x,y);c.scale(s,s);var b=walk?Math.abs(Math.sin(t*8))*-2.2:Math.sin(t*2)*.7;
 c.fillStyle='rgba(6,11,34,.28)';c.beginPath();c.ellipse(2,1,30,4,0,0,P2);c.fill();c.lineCap='round';
 [[-15,'#E9B79C',0],[13,'#E9B79C',2.6],[-8,'#FFE3D3',2.2],[19,'#FFE3D3',.5]].forEach(function(l){var a=walk?Math.sin(t*8+l[2])*7:0;c.strokeStyle=l[1];c.lineWidth=5.4;c.beginPath();c.moveTo(l[0],-15);c.lineTo(l[0]+a,-2);c.stroke();c.strokeStyle='#0D1B3E';c.lineWidth=5.4;c.beginPath();c.moveTo(l[0]+a,-2);c.lineTo(l[0]+a+.8,-1.4);c.stroke()});
 c.translate(0,b);var w=[[-25,-27,9],[-20,-38,10],[-7,-45,11],[8,-46,11],[20,-38,10],[24,-26,9],[17,-16,9],[3,-13,10],[-12,-14,10],[-23,-18,8]];c.fillStyle=lg(c,0,-58,0,-4,['#FF8A45','#FF5500','#D94400']);c.beginPath();c.ellipse(0,-29,25,18,0,0,P2);c.fill();w.forEach(function(p){c.beginPath();c.arc(p[0],p[1],p[2],0,P2);c.fill()});
 c.strokeStyle='rgba(255,214,190,.75)';c.lineWidth=1.7;[[-17,-35,5.5],[-3,-40,6],[11,-37,5.5],[-10,-24,5.5],[4,-25,6]].forEach(function(p){c.beginPath();for(var k=0;k<=16;k++){var th=k*.42+3.6,r=p[2]*(1-k/21);c.lineTo(p[0]+Math.cos(th)*r,p[1]+Math.sin(th)*r)}c.stroke()});
 c.fillStyle='#FF7A33';c.beginPath();c.arc(-33,-29,5.5,0,P2);c.fill();
 c.save();c.translate(31,-39);c.rotate(Math.sin(t*1.6)*.05);c.fillStyle=lg(c,0,-14,0,16,['#FFF6F0','#FFDCC8']);c.beginPath();c.moveTo(-9,-9);c.quadraticCurveTo(0,-17,9,-8);c.quadraticCurveTo(16,3,13,11);c.quadraticCurveTo(8,18,1,13);c.quadraticCurveTo(-11,6,-9,-9);c.fill();
 c.fillStyle='#FF6A1F';[[-4,-12,6],[3,-14,5.5],[8,-11,4]].forEach(function(p){c.beginPath();c.arc(p[0],p[1],p[2],0,P2);c.fill()});
 c.fillStyle='#FFDCC8';c.beginPath();c.ellipse(-13,1,8,3.8,.5,0,P2);c.fill();
 c.strokeStyle='#0D1B3E';c.lineWidth=6.4;c.beginPath();for(var k=0;k<=18;k++){var th=-1.1-k*.3,r=9.5*(1-k/26);c.lineTo(-6+Math.cos(th)*r,-3+Math.sin(th)*r)}c.stroke();c.strokeStyle='#DCE6FF';c.lineWidth=4.2;c.stroke();
 var bl=(t%3.6)<.13;c.fillStyle='#0D1B3E';c.beginPath();c.ellipse(6,-1,2.1,bl?.4:2.7,0,0,P2);c.fill();if(!bl){c.fillStyle='#fff';c.beginPath();c.arc(6.8,-2,.8,0,P2);c.fill()}c.fillStyle='rgba(255,85,0,.38)';c.beginPath();c.ellipse(3,6,3.2,2,0,0,P2);c.fill();c.fillStyle='#0D1B3E';c.beginPath();c.ellipse(12,8,1.7,1.2,0,0,P2);c.fill();c.strokeStyle='#0D1B3E';c.lineWidth=1.1;c.beginPath();c.arc(8.6,9.4,2.5,.5,2);c.stroke();c.restore();
 c.strokeStyle='#1D4ED8';c.lineWidth=3.4;c.beginPath();c.moveTo(16,-28);c.quadraticCurveTo(23,-20,31,-24);c.stroke();c.fillStyle='#fff';c.beginPath();c.arc(25,-19,4,0,P2);c.fill();c.strokeStyle='#1D4ED8';c.lineWidth=1.2;c.stroke();c.restore()}
/* 불꽃 */
function flame(c,x,b,w,h,t,cols){c.fillStyle=lg(c,0,b-h,0,b,cols);c.beginPath();var s1=Math.sin(t*3)*w*.1,s2=Math.sin(t*4.1+1)*w*.12;c.moveTo(x,b);c.bezierCurveTo(x-w*.75,b,x-w*.6,b-h*.45,x-w*.26+s2,b-h*.62);c.bezierCurveTo(x-w*.22,b-h*.5,x-w*.12,b-h*.55,x-w*.1,b-h*.66);c.bezierCurveTo(x-w*.12,b-h*.84,x+s1,b-h*.9,x+s1*1.6,b-h);c.bezierCurveTo(x+w*.22,b-h*.78,x+w*.18,b-h*.62,x+w*.3,b-h*.55);c.bezierCurveTo(x+w*.36-s2,b-h*.62,x+w*.38,b-h*.68,x+w*.36+s2,b-h*.76);c.bezierCurveTo(x+w*.66,b-h*.45,x+w*.72,b,x,b);c.fill()}
/* 바람 무늬 */
function curl(c,x,y,s,p,col){c.save();c.translate(x,y);c.scale(s,s);c.strokeStyle=col;c.lineWidth=3/s;c.lineCap='round';c.setLineDash([260,700]);c.lineDashOffset=260-p*760;c.beginPath();c.moveTo(-170,18);c.bezierCurveTo(-90,-16,-30,30,46,4);for(var k=0;k<=30;k++){var th=1.5-k*.27,r=24*(1-k/38);c.lineTo(62+Math.cos(th)*r,-20+Math.sin(th)*r)}c.stroke();c.restore()}
function kite(c,x,y,s,t){c.save();c.translate(x,y);c.rotate(Math.sin(t*1.1)*.13+.12);c.scale(s,s);c.strokeStyle='rgba(255,255,255,.65)';c.lineWidth=1;c.beginPath();c.moveTo(0,8);c.quadraticCurveTo(10,120,120,230);c.stroke();[[-16,'#FF5500'],[16,'#DCE6FF'],[0,'#6E93FF']].forEach(function(q,i){c.strokeStyle=q[1];c.lineWidth=4;c.beginPath();for(var k=0;k<14;k++)c.lineTo(q[0]+Math.sin(t*3-k*.5+i)*k*.9,33+k*6);c.stroke()});
 c.fillStyle='#fff';c.fillRect(-27,-35,54,70);c.fillStyle='#FF5500';c.fillRect(-27,-35,54,20);c.fillStyle='#1D4ED8';c.fillRect(-27,15,54,20);c.fillStyle='#142B72';c.beginPath();c.arc(0,0,11,0,P2);c.fill();c.strokeStyle='rgba(13,27,62,.5)';c.lineWidth=1;c.strokeRect(-27,-35,54,70);c.beginPath();c.moveTo(-27,-35);c.lineTo(27,35);c.moveTo(27,-35);c.lineTo(-27,35);c.stroke();c.restore()}
function house(c,x,y,s,t){c.save();c.translate(x,y);c.scale(s,s);glow(c,0,-10,70,'255,130,60',.35);c.fillStyle='#E6ECFF';c.fillRect(-34,-26,68,28);c.fillStyle='#0D1B3E';[-35,-12,10,31].forEach(function(q){c.fillRect(q,-27,4,29)});c.fillStyle='#FFB27F';c.fillRect(-7,-20,16,22);c.fillStyle='#FF8A45';c.fillRect(-29,-19,14,12);c.strokeStyle='#A33600';c.lineWidth=1;[[-7,-20,16,22],[-29,-19,14,12]].forEach(function(q){c.strokeRect(q[0],q[1],q[2],q[3]);c.beginPath();c.moveTo(q[0]+q[2]/2,q[1]);c.lineTo(q[0]+q[2]/2,q[1]+q[3]);c.moveTo(q[0],q[1]+q[3]/2);c.lineTo(q[0]+q[2],q[1]+q[3]/2);c.stroke()});
 c.fillStyle=lg(c,0,-62,0,-20,['#3E6BF0','#142B72']);c.beginPath();c.moveTo(-54,-24);c.quadraticCurveTo(-30,-30,-24,-54);c.quadraticCurveTo(0,-49,24,-54);c.quadraticCurveTo(30,-30,54,-24);c.quadraticCurveTo(0,-17,-54,-24);c.fill();c.strokeStyle='rgba(220,230,255,.6)';for(var i=-5;i<6;i++){c.beginPath();c.moveTo(i*4.4,-51);c.quadraticCurveTo(i*5.5,-36,i*9.4,-23);c.stroke()}c.strokeStyle='#DCE6FF';c.lineWidth=3;c.beginPath();c.moveTo(-26,-55);c.quadraticCurveTo(0,-49,26,-55);c.stroke();
 for(i=0;i<3;i++){var k=(t*.18+i/3)%1;c.globalAlpha=(1-k)*.35;c.fillStyle='#fff';c.beginPath();c.arc(20+Math.sin(k*5+i)*8,-56-k*50,3+k*8,0,P2);c.fill()}c.restore()}
/* 정지 그림은 한 번만 그려 둔다 */
function still_(w,h,f){var d=Math.min(devicePixelRatio||1,2),v=document.createElement('canvas');v.width=Math.ceil(w*d);v.height=Math.ceil(h*d);var c=v.getContext('2d');c.scale(d,d);f(c);return v}
var PC=['#6E93FF','#2A55D6','#132A70'],PD=['#4A74F0','#1C40AE','#0F2260'];
function five(c,w,b,k,lit){k=k||1;peak(c,w*.1,b,w*.4,150*k,PD,-1);peak(c,w*.9,b,w*.4,150*k,PD,1);peak(c,w*.29,b,w*.38,196*k,PC,-1);peak(c,w*.71,b,w*.38,196*k,PC,1);peak(c,w*.5,b,w*.4,246*k,PC,lit||1)}

/* ---------- 상괘 여덟 장면 (글은 위쪽, 그림은 아래쪽) ---------- */
var SCB={};
function scene(c,w,h,u,t){var i,x,y,k=Math.min(w/390,1.5),key=u+'_'+w+'_'+h,B=SCB[key];
 function base(f){if(!B){SCB={};B=SCB[key]=still_(w,h,f)}c.drawImage(B,0,0,w,h)}
 if(u===1){base(function(c){sky(c,w,h,[[0,'#060B22'],[.5,'#17367F'],[.78,'#3E67E6'],[1,'#FFB27F']]);sunD(c,w/2,h*.84,54*k)});starry(c,w,h*.7,70,t);[[.16,.93,1.15,.95,6],[.86,.9,1.1,.95,-5],[.5,1,1.7,1,4],[.2,1.02,1.5,1,-4],[.88,1.03,1.5,1,5]].forEach(function(q,i){cloud(c,w*q[0]+Math.sin(t*.3+i)*q[4]*2,h*q[1],q[2]*k,q[3])});crane(c,((t*22)%(w+160))-80,h*.76+Math.sin(t*.6)*8,.8*k,t)}
 if(u===2){base(function(c){sky(c,w,h*.72);moonD(c,w*.5,h*.065,15*k);peak(c,w*.08,h*.72,w*.5,90*k,PD,-1);peak(c,w*.95,h*.72,w*.55,104*k,PD,1);c.fillStyle=lg(c,0,h*.7,0,h,['#4C74EE','#17379A','#0B1740']);c.fillRect(0,h*.7,w,h)});starry(c,w,h*.55,50,t);
  c.fillStyle='rgba(255,255,255,.75)';for(i=0;i<9;i++){var ww=(16+i*9)*k+Math.sin(t*2+i)*7;c.globalAlpha=.75-i*.07;c.fillRect(w*.5-ww/2+Math.sin(t*1.1+i)*5,h*.72+i*h*.028,ww,2)}c.globalAlpha=1;for(i=0;i<3;i++){var r=(t*.3+i/3)%1;c.strokeStyle='rgba(230,238,255,'+(1-r)*.7+')';c.lineWidth=1.5;c.beginPath();c.ellipse(w*[.3,.72,.5][i],h*[.8,.78,.95][i],r*70*k,r*13*k,0,0,P2);c.stroke()}
  pad(c,w*.13,h*.86,46*k);pad(c,w*.87,h*.84,42*k);pad(c,w*.72,h*.95,56*k);pad(c,w*.34,h*.97,48*k);lotus(c,w*.14,h*.85,1.05*k,t);lotus(c,w*.86,h*.83,.85*k,t+1);lotus(c,w*.68,h*.945,1.25*k,t+2);lotus(c,w*.37,h*.96,.6*k,t+3,.45)}
 if(u===3){base(function(c){sky(c,w,h,[[0,'#060B22'],[.55,'#1A2E78'],[1,'#8A3410']]);peak(c,w*.06,h,w*.5,120*k,['#2F4FAE','#13245E','#3A1C2C'],1);peak(c,w*.94,h,w*.5,130*k,['#2F4FAE','#13245E','#3A1C2C'],-1)});starry(c,w,h*.6,50,t);glow(c,w/2,h*.93,w*.62*(1+Math.sin(t*5)*.03),'255,100,30',.8);
  var fb=h*1.0;flame(c,w/2,fb,150*k,h*.33,t,['#FF5500','#F04A00','#FF7A33']);flame(c,w/2-2,fb,104*k,h*.235,t*1.2+1,['#FF8A45','#FF9A5C','#FFC9A6']);flame(c,w/2+2,fb,58*k,h*.14,t*1.4+2,['#FFD9C2','#FFFFFF','#FFFFFF']);for(i=0;i<40;i++){var q=(t*(.16+RN(i)*.2)+RN(i+7))%1;x=w*.5+(RN(i+3)-.5)*w*(.35+q*.7)+Math.sin(t*2+i)*8;y=h*(1-q*.95);c.globalAlpha=(1-q)*.95;c.fillStyle=i%3?'#FF7A33':'#FFE3CC';c.beginPath();c.arc(x,y,(1-q)*2.6+.6,0,P2);c.fill()}c.globalAlpha=1}
 if(u===4){base(function(c){sky(c,w,h,[[0,'#060B22'],[.5,'#13296B'],[1,'#3A60D8']]);five(c,w,h*1.02,.55*k)});var ph=t%4.2,sd=Math.floor(t/4.2),on=ph<.6?1-ph/.6:0,lx=w*(sd%2?.17:.83);if(on){c.fillStyle='rgba(200,214,255,'+on*.18+')';c.fillRect(0,0,w,h);glow(c,lx,h*.16,190*k,'255,170,120',on*.7);[[9,'rgba(255,110,40,.5)'],[3.4,'#FFF1E8']].forEach(function(q){c.globalAlpha=on;c.strokeStyle=q[1];c.lineWidth=q[0];c.lineJoin='round';c.beginPath();x=lx;c.moveTo(x,h*.12);for(i=1;i<9;i++)c.lineTo(lx+(RN(sd*7+i)-.5)*46*k,h*(.12+i*.082));c.stroke()});c.globalAlpha=1}
  var dk=['#C9D7FF','#5478E8','#1E3C96'];[[.5,.035,1.1],[.3,.045,.9],[.72,.04,.95],[.04,.13,1.1],[.97,.12,1.15]].forEach(function(q,i){cloud(c,w*q[0]+Math.sin(t*.4+i*2)*9,h*q[1],q[2]*k,1,dk)});for(i=0;i<50;i++){y=((RN(i)+t*(.8+RN(i+4)*.4))%1)*h;x=RN(i+20)*w;c.strokeStyle='rgba(220,230,255,.38)';c.lineWidth=1.3;c.beginPath();c.moveTo(x,y);c.lineTo(x-4,y+16);c.stroke()}}
 if(u===5){base(function(c){sky(c,w,h,[[0,'#081030'],[.5,'#1C3F9C'],[.85,'#6E93FF'],[1,'#C9D7FF']]);for(var i=0;i<3;i++){c.fillStyle=['#3E67E6','#2147B8','#0F2260'][i];c.beginPath();c.moveTo(0,h);for(x=0;x<=w+8;x+=8)c.lineTo(x,h*(.86+i*.045)+Math.sin(x/70+i*2)*9);c.lineTo(w+8,h);c.fill()}});starry(c,w,h*.4,36,t);[[.2,.5,.7],[.8,.55,.7],[.2,.62,.8],[.72,.76,1.05],[.32,.84,.9]].forEach(function(q,i){curl(c,w*q[0],h*q[1],q[2]*k,(t*.22+i*.23)%1,i%2?'rgba(255,255,255,.75)':'rgba(255,170,120,.9)')});
  for(i=0;i<34;i++){x=(i+.5)*w/34;y=h*1.01;var bn=16+Math.sin(t*1.7+i*.35)*9,hh=(38+RN(i)*34)*k;c.strokeStyle='#A9BFFF';c.lineWidth=1.7;c.beginPath();c.moveTo(x,y);c.quadraticCurveTo(x+2,y-hh*.6,x+bn,y-hh);c.stroke();c.strokeStyle=i%3?'#FFE3D3':'#FF8A45';c.lineWidth=5;c.lineCap='round';c.beginPath();c.moveTo(x+bn,y-hh);c.quadraticCurveTo(x+bn+5,y-hh-7,x+bn+14,y-hh-7);c.stroke()}kite(c,w*.83,h*.17+Math.sin(t*.9)*8,.78*k,t)}
 if(u===6){base(function(c){sky(c,w,h*.8);moonD(c,w*.84,h*.12,22*k);peak(c,w*.12,h*.78,w*.42,92*k,PD,1);peak(c,w*.33,h*.78,w*.3,60*k,PD,1);c.fillStyle=lg(c,0,h*.77,0,h,['#4C78F5','#1B45BD']);c.fillRect(0,h*.775,w,h)});starry(c,w,h*.5,56,t);var bx=w*.66+Math.sin(t*.25)*w*.16,by=h*.79+Math.sin(t*1.3+bx/70)*3.5;c.save();c.translate(bx,by);c.rotate(Math.sin(t*1.4)*.05);c.scale(k,k);c.strokeStyle='#FFE3D3';c.lineWidth=2.4;c.beginPath();c.moveTo(-2,-6);c.lineTo(-2,-68);c.stroke();c.fillStyle=lg(c,0,-66,0,-12,['#FF5500','#FF9A60']);c.beginPath();c.moveTo(0,-66);c.quadraticCurveTo(38,-46,32,-13);c.lineTo(0,-13);c.fill();c.strokeStyle='rgba(255,255,255,.6)';c.lineWidth=1;[-52,-39,-26].forEach(function(q){c.beginPath();c.moveTo(0,q);c.lineTo(26+(q+52)*.3,q);c.stroke()});c.fillStyle='#fff';c.beginPath();c.moveTo(-34,-7);c.quadraticCurveTo(0,3,38,-9);c.quadraticCurveTo(28,13,0,13);c.quadraticCurveTo(-24,13,-34,-7);c.fill();c.restore();waves(c,w,h*.83,7,26*k,t)}
 if(u===7){base(function(c){sky(c,w,h);sunD(c,w*.86,h*.12,21*k);moonD(c,w*.13,h*.12,19*k);five(c,w,h*1.02,.86*k)});starry(c,w,h*.45,46,t);[[.1,.8,.8,.7],[.92,.86,.9,.75],[.55,.93,1.2,.85]].forEach(function(q,i){cloud(c,w*q[0]+Math.sin(t*.25+i*2)*16,h*q[1],q[2]*k,q[3])});pine(c,w*.09,h*1.01,1.05*k);pine(c,w*.93,h*1.01,1.15*k,-1);crane(c,((t*20)%(w+140))-70,h*.67+Math.sin(t*.7)*6,.55*k,t)}
 if(u===8){base(function(c){sky(c,w,h,[[0,'#081030'],[.5,'#234AB2'],[.7,'#FF9A60'],[.75,'#FFD2B4'],[1,'#fff']]);sunD(c,w*.24,h*.7,30*k);['#5C80EE','#3A62DC','#234AB8','#17368F','#0F2362'].forEach(function(q,i){c.fillStyle=lg(c,0,h*(.7+i*.06),0,h,[q,'#0D1B3E']);c.beginPath();c.moveTo(0,h);for(x=0;x<=w+8;x+=8)c.lineTo(x,h*(.72+i*.058)+Math.sin(x/(80+i*14)+i*1.7)*8);c.lineTo(w+8,h);c.fill();c.strokeStyle='rgba(220,230,255,.22)';c.lineWidth=1.2;for(var j=1;j<4;j++){c.beginPath();for(x=0;x<=w+8;x+=8)c.lineTo(x,h*(.72+i*.058)+j*7+Math.sin(x/(80+i*14)+i*1.7)*8);c.stroke()}})});starry(c,w,h*.45,40,t);house(c,w*.76,h*.835,.95*k,t);pine(c,w*.94,h*.86,.7*k,-1);var gr=still?1:1-Math.pow(1-clamp(t/2.2,0,1),3);for(i=0;i<22;i++){x=(i+.5)*w/22;y=h*1.01;var h2=(34+RN(i)*20)*gr*k,sw=Math.sin(t*1.5+i*.5)*4+4;c.strokeStyle='#FFD2B4';c.lineWidth=1.8;c.beginPath();c.moveTo(x,y);c.quadraticCurveTo(x,y-h2*.6,x+sw,y-h2);c.stroke();for(var e=0;e<6;e++){c.fillStyle=e%2?'#FF7A33':'#FFB27F';c.beginPath();c.ellipse(x+sw*(1-e*.06)+(e%2?3:-3),y-h2+e*4-6,2.4,4,e%2?.5:-.5,0,P2);c.fill()}}}
}
var CSS=`:host{display:block;color:#0D1B3E;font-size:17px;line-height:1.7;word-break:keep-all;overflow-wrap:break-word;text-align:left}*{box-sizing:border-box;margin:0;padding:0}button,input{font:inherit;color:inherit;border:0;background:none;-webkit-tap-highlight-color:transparent}button{cursor:pointer;touch-action:manipulation}button:focus-visible,a:focus-visible,input:focus-visible{outline:3px solid #FF5500;outline-offset:2px}[hidden]{display:none!important}.st{position:relative;height:640px;overflow:hidden;background:#0D1B3E;isolation:isolate}.bg{position:absolute;inset:0;width:100%;height:100%;z-index:-1}.hd{position:absolute;left:22px;top:22px;color:#fff;transition:opacity .4s,transform .4s}.k{font-size:16px;font-weight:600}.ti{font:700 30px/1.4 TJ,"Nanum Myeongjo",serif;letter-spacing:-.02em;margin-top:4px}.fm{position:absolute;left:16px;right:16px;bottom:16px;max-width:480px;margin:auto;background:#fff;border-radius:16px;padding:16px;transition:opacity .35s,transform .45s,visibility .45s}.sg{display:grid;grid-template-columns:1fr 1fr;background:#EDF0FF;border-radius:10px;padding:4px;margin-bottom:10px}.sg button{height:40px;border-radius:8px;font-size:16px;font-weight:600}.sg [aria-checked=true]{background:#fff;color:#1D4ED8;font-weight:800;box-shadow:0 1px 3px rgba(13,27,62,.18)}label{display:block;font-size:15px;font-weight:700;line-height:1.5}input{width:100%;height:54px;background:#F3F5F9;border-radius:10px;padding:0 16px;font-size:22px;font-weight:700;letter-spacing:.02em;font-variant-numeric:tabular-nums;margin-top:4px}input::placeholder{color:#5F6982;font-weight:500;font-size:18px}.ec{font-size:15px;line-height:1.5;min-height:23px;margin:6px 0 10px;color:#4E5872}.ec.bad{color:#C23A00;font-weight:700}.go{display:block;width:100%;min-height:54px;border-radius:12px;background:#FF5500;color:#0D1B3E;font-size:19px;font-weight:800}.go:active{transform:scale(.985)}.rt{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:space-between;padding:24px 16px 14px;color:#fff;opacity:0;visibility:hidden;transform:scale(.94);transition:opacity .45s .2s,transform .55s .2s,visibility 0s .2s}[data-p=rite] .rt{opacity:1;visibility:visible;transform:none}[data-p=rite] .fm{opacity:0;visibility:hidden;transform:translateY(60px)}[data-p=rite] .hd{opacity:0;transform:translateY(-20px)}.sl{display:flex;gap:14px;margin-top:6px;list-style:none}.sl li{position:relative;width:84px;height:112px;border-radius:10px;text-align:center;padding-top:12px;background:linear-gradient(#2A55D6,#122868);box-shadow:inset 0 0 0 1.5px rgba(205,219,255,.55),inset 0 0 0 5px rgba(13,27,62,.35),0 8px 18px rgba(6,11,34,.4);transform-origin:50% -20px;animation:sway 3.6s ease-in-out infinite}.sl li:nth-child(2){animation-delay:-1.2s}.sl li:nth-child(3){animation-delay:-2.3s}.sl li:before{content:"";position:absolute;left:50%;top:-40px;width:2px;height:44px;margin-left:-1px;background:#FF7A33}.sl li:after{content:"";position:absolute;left:50%;top:-1px;width:10px;height:10px;margin-left:-5px;border-radius:50%;background:#fff;box-shadow:inset 0 0 0 2.5px #FF5500}@keyframes sway{0%,100%{transform:rotate(-1.6deg)}50%{transform:rotate(1.6deg)}}.sl i{display:block;font-style:normal;font-size:15px;line-height:1.4}.sl b{display:block;font:700 46px/1.2 TJ,"Nanum Myeongjo",serif}.sl .on{background:linear-gradient(#fff,#E6ECFF);color:#0D1B3E;box-shadow:inset 0 0 0 2.5px #FF5500,0 0 26px rgba(255,122,51,.75);animation:hit .5s}@keyframes hit{0%{transform:rotateY(90deg) scale(1.3)}60%{transform:rotateY(0) scale(1.06)}}.tong{width:200px;height:310px}.tong svg{display:block;overflow:visible}.ts{transform-origin:150px 134px;animation:sway 2.4s ease-in-out infinite}.ts{animation-duration:2.1s}.tg{transform-origin:100px 285px;animation:idle 2.8s ease-in-out infinite}@keyframes idle{0%,70%,100%{transform:rotate(0)}78%{transform:rotate(-3deg)}86%{transform:rotate(3deg)}94%{transform:rotate(-1.5deg)}}.tip{text-shadow:0 1px 8px #060B22;font-size:19px;font-weight:700}.sk{background:#060B22;color:#fff;border-radius:22px;min-height:44px;padding:0 16px;font-size:16px;font-weight:600}.fly{position:absolute;left:0;top:0;width:28px;height:120px;border-radius:6px;background:linear-gradient(#FF5500 0 26px,#fff 26px);color:#0D1B3E;display:grid;place-items:center;z-index:3;font:700 24px/1 TJ,serif;box-shadow:0 0 24px rgba(255,125,61,.8)}.fl{position:absolute;inset:0;background:#FF6A1F;clip-path:circle(0);z-index:4;pointer-events:none}.rs{outline:0;background:#fff}.em{position:relative;height:520px;overflow:hidden;background:#0D1B3E;animation:open .8s cubic-bezier(.2,.8,.2,1)}@keyframes open{0%{clip-path:inset(0 50%)}100%{clip-path:inset(0)}}.em canvas{position:absolute;inset:0;width:100%;height:100%}.et{position:relative;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:flex-start;color:#fff;text-align:center;padding:62px 20px 0;background:linear-gradient(rgba(6,11,34,.1),rgba(6,11,34,.42) 34%,rgba(6,11,34,.3) 56%,rgba(6,11,34,0) 74%)}.et p{text-shadow:0 1px 10px rgba(7,13,38,.8)}.who{font-size:17px;font-weight:600}.hx{display:grid;gap:9px;width:104px;margin:16px 0 8px}.hx i{box-shadow:0 0 18px rgba(255,110,40,.55);height:12px;border-radius:2px;background:#FF5500;transform-origin:center;animation:bar .5s cubic-bezier(.2,1.4,.4,1) both}.hx .n{box-shadow:none;background:linear-gradient(90deg,#FF5500 0 43%,transparent 43% 57%,#FF5500 57%)}@keyframes bar{0%{transform:scaleX(0);opacity:0}}.no{font-size:19px;font-weight:600}.no b{font:700 44px/1.3 TJ,serif}.big{font:700 29px/1.45 TJ,"Nanum Myeongjo",serif;letter-spacing:-.02em;margin-top:6px;max-width:15em;animation:up .7s .9s both}@keyframes up{0%{opacity:0;transform:translateY(14px)}}.bd{padding:8px 20px 24px}.bd section{padding:26px 0;border-bottom:1px solid #E6E9F0}.bd .ac{border:0;padding-bottom:0}.rv{opacity:0;transform:translateY(22px);transition:opacity .6s,transform .6s}.rv.in{opacity:1;transform:none}h3{font-size:21px;line-height:1.4;font-weight:800;margin-bottom:8px}.bd p+p{margin-top:8px}.lead{font-size:19px;font-weight:700;color:#1D4ED8}.sm{font-size:15px;color:#4E5872}section{position:relative}.cv{display:block;width:100%;height:auto;cursor:pointer}.hill{position:relative;border-radius:16px;overflow:hidden;margin-top:14px}.c1{animation:dr 9s ease-in-out infinite alternate}.c2{animation:dr 12s ease-in-out infinite alternate-reverse}@keyframes dr{to{transform:translateX(46px)}}.ln{stroke-dasharray:1;stroke-dashoffset:1}.in .ln{stroke-dashoffset:0;transition:stroke-dashoffset 1.8s .2s ease-out}.sh{position:absolute;left:0;top:0;width:100%;pointer-events:none}.mc{background:#F3F5F9;border-radius:12px;padding:14px 16px;min-height:128px;margin-top:12px}.mh{display:flex;flex-wrap:wrap;gap:2px 10px;align-items:center;font-size:15px}.mh b{font-size:17px}.mh span{color:#4E5872}.mh em{font-style:normal;font-weight:800;color:#C23A00}.mh .lo{color:#1D4ED8}.bd .mc p+p{margin-top:2px}.mt{font-weight:800;font-size:18px}.ms{display:grid;grid-template-columns:repeat(6,1fr);gap:6px;margin-top:10px}.ms button{min-height:44px;border-radius:9px;background:#EDF0FF;font-size:15px;font-weight:700;color:#0D1B3E}.ms .t0{box-shadow:inset 0 -3px #FF5500}.ms [aria-pressed=true]{background:#0D1B3E;color:#fff}.ply,.gh{display:block;width:100%;min-height:50px;border-radius:12px;border:1.5px solid #1D4ED8;color:#1D4ED8;font-weight:700;font-size:17px;margin-top:10px}.ct{margin-top:14px;position:relative;padding-left:58px}.ic{position:absolute;left:0;top:2px}.ct+.ct{margin-top:20px}.cn{display:flex;align-items:center;justify-content:space-between;font-size:18px}.bd .ct p+p{margin-top:2px}.pt{display:flex;gap:5px}.pt i{width:22px;height:8px;border-radius:4px;background:#D3D9E4}.in .pt .f{background:#FF5500;transition:background .3s}.two{display:grid;gap:22px}ul{list-style:none}li{position:relative}.two li{padding-left:16px}.two li:before{content:"";position:absolute;left:0;top:.72em;width:6px;height:6px;border-radius:50%;background:#FF5500}.two div+div li:before{background:#1D4ED8}.lk{display:grid;grid-template-columns:1fr 1fr;gap:14px 16px}.lk dt{font-size:15px;color:#4E5872}.lk dd{font-weight:800;font-size:18px;line-height:1.4}.tr{display:block;position:relative;overflow:hidden;isolation:isolate;min-height:190px;background:#0D1B3E;color:#fff;text-decoration:none;border-radius:14px;padding:16px 18px;margin-top:18px}.tr canvas{position:absolute;inset:0;width:100%;height:100%;z-index:-1}.tr:after{content:'';position:absolute;inset:0;z-index:-1;background:linear-gradient(rgba(6,11,34,.72),rgba(6,11,34,.35) 55%,transparent)}.tr span,.tr em{display:block;font-style:normal;font-size:15px}.tr b{font-size:20px}.fm2{margin-top:18px;display:flex;flex-wrap:wrap;gap:8px}.fm2 p{width:100%;font-weight:700;font-size:16px}.bd .fm2 button{min-height:44px;padding:0 14px;border-radius:10px;background:#EDF0FF;font-size:15px;font-weight:700}.fm2 [aria-current]{background:#0D1B3E!important;color:#fff}.ac .sm{margin-top:14px}@media(min-width:560px){.ti{font-size:34px}.hd{left:32px;top:30px}.bd{padding:8px 32px 32px}.two{grid-template-columns:1fr 1fr}.lk{grid-template-columns:repeat(4,auto)}.big{font-size:34px}.ms{grid-template-columns:repeat(12,1fr);gap:5px}.ms button{font-size:14px}.em{height:560px}}@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}.ln{stroke-dashoffset:0}}`;
var host=document.getElementById('tojeong');if(!host||host.shadowRoot)return;
var R=host.attachShadow({mode:'open'}),still=matchMedia('(prefers-reduced-motion:reduce)').matches,embed=/\/embed\//.test(location.pathname);
var $=function(s){return R.querySelector(s)},$$=function(s){return[].slice.call(R.querySelectorAll(s))};
var track=function(n,p){try{window.gtag&&gtag('event',n,p||{})}catch(e){}};
var sum=function(a){return a.reduce(function(x,y){return x+y},0)},clamp=function(v,a,b){return Math.max(a,Math.min(b,v))};
R.innerHTML='<style>'+CSS+'</style>'+`
<div class="st" data-p="form">
 <canvas class="bg" aria-hidden="true"></canvas>
 <div class="hd"><p class="k">丁未年 붉은 양의 해</p><p class="ti">2027년, 어떤 괘가<br>나를 기다릴까요?</p></div>
 <form class="fm" novalidate>
  <div class="sg" role="radiogroup" aria-label="생일 종류"><button type="button" role="radio" aria-checked="true" data-c="s">양력</button><button type="button" role="radio" aria-checked="false" data-c="l">음력</button></div>
  <label for="b">태어난 날 8자리</label>
  <input id="b" inputmode="numeric" autocomplete="off" maxlength="12" placeholder="예: 1990 05 15" aria-describedby="e">
  <p id="e" class="ec" aria-live="polite">생일은 저장하지 않아요</p>
  <button class="go" type="submit">내 괘 뽑기</button>
 </form>
 <div class="rt" aria-hidden="true">
  <ol class="sl"><li><i>첫째</i><b></b></li><li><i>둘째</i><b></b></li><li><i>셋째</i><b></b></li></ol>
  <button type="button" class="tong" aria-label="산통 흔들기">${tongSVG()}</button>
  <p class="tip" aria-live="polite">산통을 눌러 흔드세요</p>
  <button type="button" class="sk">한 번에 보기</button>
 </div>
 <div class="fl"></div>
</div>
<div class="rs" hidden tabindex="-1"></div>`;

function tongSVG(){var s='';[[-33,60],[-22,82],[-11,70],[1,96],[12,78],[23,88],[34,66]].forEach(function(q,i){var x=100+q[0],y=100-q[1];s+='<g class="s"><g transform="rotate('+(q[0]/4)+' '+x+' 170)"><rect x="'+(x-5.5)+'" y="'+y+'" width="11" height="170" rx="4" fill="url(#k1)"/><path d="M'+(x-5.5)+' '+(y+4)+'q0-4 4-4h3q4 0 4 4v16h-11z" fill="#FF5500"/><path d="M'+x+' '+(y+28)+'v26" stroke="#8FABFF" stroke-width="1.4"/></g></g>'});
 var pt='';[0,1,2,3,4].forEach(function(i){var x=62+i*19;pt+='<path d="M'+(x-9)+' 262a9 9 0 0118 0M'+(x-5)+' 262a5 5 0 0110 0"/>'});
 return '<svg viewBox="0 0 200 310" width="200" height="310"><defs><linearGradient id="k1"><stop stop-color="#C9D7FF"/><stop offset=".4" stop-color="#fff"/><stop offset="1" stop-color="#A9BFFF"/></linearGradient><linearGradient id="k2"><stop stop-color="#0B1740"/><stop offset=".16" stop-color="#2350D8"/><stop offset=".3" stop-color="#7C9EFF"/><stop offset=".42" stop-color="#2F5FEA"/><stop offset=".74" stop-color="#163A9E"/><stop offset=".93" stop-color="#0D1F57"/><stop offset="1" stop-color="#3059D4"/></linearGradient><linearGradient id="k3"><stop stop-color="#A83700"/><stop offset=".3" stop-color="#FF9A60"/><stop offset=".5" stop-color="#FF5500"/><stop offset="1" stop-color="#B53C00"/></linearGradient></defs><ellipse cx="100" cy="292" rx="70" ry="11" fill="#060B22" opacity=".5"/><g class="tg"><ellipse cx="100" cy="112" rx="53" ry="14" fill="#060B22"/>'+s+'<path d="M47 112a53 14 0 00106 0l-4 166a49 13 0 01-98 0z" fill="url(#k2)"/><path d="M47 112a53 14 0 00106 0v9a53 14 0 01-106 0z" fill="url(#k3)"/><path d="M50.800 266a49 13 0 0098.400 0l-.4 13a49 13 0 01-97.600 0z" fill="url(#k3)"/><g fill="none" stroke="#C9D7FF" stroke-width="1.5" opacity=".75">'+pt+'</g><circle cx="100" cy="194" r="33" fill="#fff"/><circle cx="100" cy="194" r="28.500" fill="none" stroke="#FF5500" stroke-width="1.800"/><text x="100" y="208" text-anchor="middle" fill="#0D1B3E" font-size="38" font-weight="700" font-family="TJ,serif">運</text><g class="ts"><path d="M150 134q12 8 9 24" fill="none" stroke="#FF5500" stroke-width="3"/><circle cx="159" cy="162" r="6.500" fill="#fff" stroke="#FF5500" stroke-width="2.500"/><path d="M153 169h12l3 44q-9 5-18 0z" fill="url(#k3)"/><path d="M156 172l-2 41M159 172v43M162 172l2 41" stroke="#FFD2B4" stroke-width="1"/></g></g></svg>'}
/* ---------- 하늘 장면 ---------- */
var st=$('.st'),bg=$('.bg'),X=bg.getContext('2d'),W=0,H=0,T0=performance.now(),vis=true,phase='form',px=0,pxt=0,burst=[],raf=0;
var rnd=(function(s){return function(){s=(s*16807)%2147483647;return s/2147483647}})(77);
var stars=[],lamps=[];for(var i=0;i<90;i++)stars.push([rnd(),rnd()*.62,rnd()*1.3+.4,rnd()*6]);for(i=0;i<9;i++)lamps.push([rnd(),rnd(),.5+rnd()*.7,rnd()*6]);
function size(){var r=st.getBoundingClientRect();if(!r.width)return;var d=Math.min(devicePixelRatio||1,2);W=r.width;H=r.height;bg.width=W*d;bg.height=H*d;X.setTransform(d,0,0,d,0,0)}
var LA=null;
function layers(){var hz=Math.max(300,H-304);LA={w:W,h:H,hz:hz,rs:lg(X,0,0,0,H,[[0,'#060B22'],[.45,'#122868'],[.85,'#3059D4'],[1,'#5C80EE']]),sky:still_(W,H,function(c){sky(c,W,hz+10,[[0,'#060B22'],[.4,'#122868'],[.75,'#3059D4'],[1,'#8FABFF']]);}),
 five:still_(W+40,H,function(c){var k=Math.min(1,W/520)*.3+.64;five(c,W+40,hz+12,k*Math.min(1,hz/330))}),
 fg:still_(W+60,H,function(c){[['#3E67E6','#17368F',hz-14,11,96],['#1B3E9E','#0D1B3E',hz+16,8,120]].forEach(function(q,i){c.fillStyle=lg(c,0,q[2],0,q[2]+70,[q[0],q[1]]);c.beginPath();c.moveTo(0,H);for(var x=0;x<=W+64;x+=6)c.lineTo(x,q[2]+Math.sin(x/q[4]+i*2)*q[3]);c.lineTo(W+64,H);c.fill();c.strokeStyle='rgba(220,230,255,.35)';c.lineWidth=1.3;for(var j=0;j<3;j++){c.beginPath();for(x=0;x<=W+64;x+=6)c.lineTo(x,q[2]+j*8+Math.sin(x/q[4]+i*2)*q[3]);c.stroke()}});
  pine(c,46,hz+20,1.12);pine(c,W+14,hz+22,1.3,-1);pine(c,W-34,hz+18,.75,1)})}}
function draw(now){if(!W)return;if(!LA||LA.w!==W||LA.h!==H)layers();var t=Math.max(0,now-T0)/1000,rise=still?1:1-Math.pow(1-clamp(t/2.2,0,1),3),rit=phase==='rite',hz=LA.hz;px+=(pxt-px)*.06;
 if(rit){rsc=Math.min(1,rsc+.04);X.fillStyle=LA.rs;X.fillRect(0,0,W,H);starry(X,W,H*.8,110,t);var rx=W/2,ry=H*.56;glow(X,rx,ry,250,'70,115,255',.55);X.save();X.translate(rx,ry);X.rotate(t*.05);X.strokeStyle='rgba(205,219,255,.3)';X.lineWidth=1.4;[150,172].forEach(function(r){X.beginPath();X.arc(0,0,r*rsc,0,P2);X.stroke()});
  U.forEach(function(u,i){X.save();X.rotate(i*P2/8);X.translate(0,-161*rsc);X.fillStyle='rgba(255,170,120,.75)';u.b.forEach(function(b,j){var y=-7+j*6;if(b)X.fillRect(-11,y,22,3);else{X.fillRect(-11,y,9,3);X.fillRect(2,y,9,3)}});X.restore()});X.restore();
  waves(X,W,H-62,5,24,t,1);[[.06,.84,.9],[.95,.8,1],[.1,.3,.55],[.93,.42,.5]].forEach(function(q,i){cloud(X,W*q[0]+Math.sin(t*.3+i)*10,H*q[1],q[2],.8)})}
 else{rsc=.5;X.drawImage(LA.sky,0,0,W,H);starry(X,W,hz*.8,80,t);sunD(X,W*.8+px*6,hz*.36+(1-rise)*hz*.7,Math.min(36,W*.09));cloud(X,W*.6+Math.sin(t*.2)*18-px*8,hz*.55,.62,.55);X.drawImage(LA.five,-20-px*12,(1-rise)*36,W+40,H);
  cloud(X,W*.13+Math.sin(t*.22)*14-px*18,hz-46,.85,.92);cloud(X,W*.9+Math.sin(t*.18+2)*16-px*18,hz-66,.8,.88);
  lamps.slice(0,6).forEach(function(l,i){var p=(t*.028*l[2]+l[1])%1,y=hz-20-p*hz*.62,a=clamp(p*8,0,1)*clamp((1-p)*4,0,1);lamp(X,W*(.12+.76*((i*.618)%1))+Math.sin(t*.5+l[3])*10+px*14,y,.45+l[2]*.42,a,t)});
  X.drawImage(LA.fg,-30-px*30,0,W+60,H);var tr=W+120,m=still?W*.4:((t*24+W*.35+60)%tr)-60;sheep(X,m,hz+13+Math.sin((m+30+px*30)/120+2)*8+4,1.02,t,!still);crane(X,((t*26+W*.1)%(W+200))-100,hz*.6+Math.sin(t*.6)*9,.5,t)}
 burst=burst.filter(function(p){p[0]+=p[2];p[1]+=p[3];p[3]+=.12;p[4]-=.018;if(p[4]<=0)return false;X.globalAlpha=p[4];X.fillStyle=p[5];X.save();X.translate(p[0],p[1]);X.rotate(p[4]*9);X.fillRect(-3,-2,6,4);X.restore();return true});X.globalAlpha=1}
var rsc=.5;
function loop(n){raf=0;if(!vis||document.hidden||phase==='done')return;draw(n);if(!still)raf=requestAnimationFrame(loop)}
function kick(){if(!raf)raf=requestAnimationFrame(loop)}
function pop(x,y,n){for(var i=0;i<n;i++){var a=Math.random()*6.3,v=1+Math.random()*4;burst.push([x,y,Math.cos(a)*v,Math.sin(a)*v-2,1,['#FF5500','#fff','#8FABFF'][i%3]])}}
size();draw(T0);kick();
new ResizeObserver(function(){if(phase!=='done'){size();draw(performance.now());kick()}}).observe(st);
new IntersectionObserver(function(e){vis=e[0].isIntersecting;if(vis)kick()}).observe(st);document.addEventListener('visibilitychange',kick);
st.addEventListener('pointermove',function(e){pxt=(e.clientX-st.getBoundingClientRect().left)/W-.5});

/* ---------- 입력 ---------- */
var inp=$('#b'),ec=$('.ec'),cal='s',me=null,fam=[];
function parse(){var d=inp.value.replace(/\D/g,'');if(d.length<8)return null;d=d.slice(0,8);var y=+d.slice(0,4),m=+d.slice(4,6),q=+d.slice(6);
 if(y<1901||y>2027)return'태어난 해는 1901년부터 2027년까지 볼 수 있어요';if(m<1||m>12)return'달은 01부터 12까지예요';
 if(cal==='s'){var t=new Date(Date.UTC(y,m-1,q));if(q<1||t.getUTCMonth()!==m-1)return'달력에 없는 날짜예요';var l=s2l(y,m,q);return l}
 if(q<1||q>30)return'음력 날짜는 01부터 30까지예요';var z=0;months(y).forEach(function(a){if(a[0]===m)z=Math.max(z,a[2])});if(q>z)return'그해 음력 '+m+'월은 '+z+'일까지예요';return{y:y,m:m,d:q,leap:0}}
function echo(){var r=parse();ec.classList.toggle('bad',typeof r==='string');inp.setAttribute('aria-invalid',typeof r==='string');
 if(!r){ec.textContent='생일은 저장하지 않아요';return null}if(typeof r==='string'){ec.textContent=r;return null}
 ec.textContent='음력 '+r.y+'년 '+(r.leap?'윤':'')+r.m+'월 '+r.d+'일 · '+DDI[((r.y-4)%12+12)%12]+'띠';return r}
inp.addEventListener('input',function(){var d=inp.value.replace(/\D/g,'').slice(0,8),end=inp.selectionStart===inp.value.length;if(end)inp.value=[d.slice(0,4),d.slice(4,6),d.slice(6)].filter(Boolean).join(' ');echo()});
$$('.sg button').forEach(function(b){b.addEventListener('click',function(){cal=b.dataset.c;$$('.sg button').forEach(function(x){x.setAttribute('aria-checked',x===b)});echo()})});
$('.fm').addEventListener('submit',function(e){e.preventDefault();var r=echo();if(!r){if(!ec.classList.contains('bad')){ec.textContent='생일 8자리를 넣어 주세요';ec.classList.add('bad')}inp.focus();return}
 me=gua(r,2027);me.lu=r;inp.blur();track('tojeong_draw',{gua:''+me.u+me.m+me.l});if(still)show(me);else rite()});

/* ---------- 괘 뽑기 ---------- */
var step=0,busy=false,tk=0;
function rite(){phase='rite';st.dataset.p='rite';step=0;busy=false;tk++;$('.rt').setAttribute('aria-hidden','false');$$('.sl li').forEach(function(l){l.className='';l.lastChild.textContent=''});$('.tip').textContent='산통을 눌러 흔드세요';top_();kick()}
function top_(){var r=host.getBoundingClientRect();if(r.top<0||r.top>innerHeight*.35)scrollTo({top:scrollY+r.top-(embed?0:76),behavior:still?'auto':'smooth'})}
function shake(fast){if(busy||step>2)return;busy=true;var my=tk,D=fast?420:820,tong=$('.tg'),n=[me.u,me.m,me.l][step];try{navigator.vibrate&&navigator.vibrate([40,40,40,40,60])}catch(e){}
 tong.animate([0,-9,8,-10,9,-7,6,-3,0].map(function(a,i){return{transform:'translateY('+(i%2?-7:0)+'px) rotate('+a+'deg)'}}),{duration:D,easing:'linear'});
 $$('.tg .s').forEach(function(s,i){s.animate([{transform:'translateY(0)'},{transform:'translateY('+(-6-i*3%14)+'px)'},{transform:'translateY(3px)'},{transform:'translateY('+(-10+i%5)+'px)'},{transform:'translateY(0)'}],{duration:D/2,iterations:2})});
 setTimeout(function(){if(my!==tk)return;var s=st.getBoundingClientRect(),b=$('.tong').getBoundingClientRect(),li=$$('.sl li')[step],r=li.getBoundingClientRect(),f=document.createElement('div');
  f.className='fly';f.innerHTML='<b>'+n+'</b>';st.appendChild(f);var x0=b.left+b.width/2-s.left-14,y0=b.top-s.top+30,x1=r.left+r.width/2-s.left-14,y1=r.top+r.height/2-s.top-60;
  f.animate([{transform:'translate('+x0+'px,'+y0+'px) rotate(0) scale(.8)'},{transform:'translate('+x0+'px,'+(y0-90)+'px) rotate(200deg) scale(1.25)',offset:.45},{transform:'translate('+x1+'px,'+y1+'px) rotate(360deg) scale(1)'}],{duration:fast?480:900,easing:'cubic-bezier(.3,.7,.3,1)',fill:'forwards'}).onfinish=function(){f.remove();if(my!==tk)return;
   li.className='on';li.lastChild.textContent=n;pop(r.left+r.width/2-s.left,r.top+r.height/2-s.top,26);kick();step++;busy=false;$('.tip').textContent=step<3?['','하나 나왔어요. 다시 흔드세요','마지막 하나예요'][step]:'괘가 정해졌어요';
   if(step>2)setTimeout(function(){if(my===tk)flash()},fast?350:750);else if(fast)shake(true)}},D)}
function flash(){var f=$('.fl');f.animate([{clipPath:'circle(0% at 50% 30%)',opacity:1},{clipPath:'circle(130% at 50% 30%)',opacity:1}],{duration:560,easing:'ease-in',fill:'forwards'}).onfinish=function(){show(me);f.getAnimations().forEach(function(a){a.cancel()})}}
$('.tong').addEventListener('click',function(){shake(false)});
$('.sk').addEventListener('click',function(){$('.sk').disabled=true;if(busy)setTimeout(function(){if(phase==='rite'&&step<3)shake(true)},1900);else shake(true)});

/* ---------- 풀이 ---------- */
function read(g){var s=g.u*7+g.m*3+g.l*5,o={},peak=[2,5.5,9.5][g.l-1]+(g.u%3-1)*.8;
 o.raw=[];for(var k=0;k<12;k++)o.raw.push(Math.cos((k-peak)/12*6.283)*1.15+Math.sin(k*1.9+g.m*1.3+g.u)*1+Math.cos(k*.9+g.u*2.1)*.45);
 var so=o.raw.slice().sort(function(a,b){return b-a});o.mon=[];var c=[0,0,0];
 for(k=0;k<12;k++){var rk=so.indexOf(o.raw[k]),ti=rk<4?0:rk<9?1:2,off=(s*[5,7,11][ti])%12,e=M[ti][(off+c[ti]*5)%12];c[ti]++;o.mon.push({v:o.raw[k],ti:ti,t:e[0],d:e[1]})}
 o.best=o.raw.indexOf(so[0]);o.low=o.raw.indexOf(so[11]);
 var tier=[[0,1,1,0,1],[1,0,0,1,1],[0,0,1,1,2],[1,0,2,0,1],[1,0,1,0,0],[2,1,0,1,1],[1,0,1,2,0],[0,1,0,0,1]][g.u-1].slice();var a=(g.m+g.l)%5,b=(g.m*2+g.l*3)%5;tier[a]=Math.max(0,tier[a]-1);if(b!==a)tier[b]=Math.min(2,tier[b]+1);
 o.cat=C.map(function(x,i){return{n:x.n,s:[5,4,3][tier[i]]-(tier[i]===2&&(s+i)%2?1:0),t:x.v[tier[i]][(s+i*2+g.l)%3]}});
 o.ti=T[g.u-1][g.m-1];o.num=[((g.u*9+g.m*5+g.l)%45)+1,((g.u*4+g.m*11+g.l*7)%45)+1];if(o.num[0]===o.num[1])o.num[1]=o.num[1]%45+1;return o}
function md(n){var d=new Date(n*864e5);return(d.getUTCMonth()+1)+'.'+d.getUTCDate()}
var LM=[],nn=l2n(2027,1,1);months(2027).forEach(function(a){LM.push([a[0],md(nn),md(nn+a[2]-1)]);nn+=a[2]});
var IC=['<circle cx="22" cy="24" r="17" fill="#FF5500"/><circle cx="22" cy="24" r="13" fill="none" stroke="#FFD2B4" stroke-width="1.500"/><rect x="16.500" y="18.500" width="11" height="11" fill="#fff"/><path d="M33 9l2-5 2 5 5 2-5 2-2 5-2-5-5-2z" fill="#1D4ED8"/>','<path d="M4 34q9-6 18 0V14q-9-6-18 0zM40 34q-9-6-18 0V14q9-6 18 0z" fill="#fff" stroke="#1D4ED8" stroke-width="2"/><path d="M8 19q5-2 10 0M8 25q5-2 10 0M26 25q5-2 10 0" stroke="#8FABFF" stroke-width="2" fill="none"/><path d="M41 3L30 22l-3 6 5-4L43 5z" fill="#FF5500"/>','<path d="M22 39S4 28 4 16.500A9.500 9.500 0 0122 12a9.500 9.500 0 0118 4.500C40 28 22 39 22 39z" fill="#FF5500"/><path d="M10 17a5 5 0 015-5" stroke="#FFD2B4" stroke-width="2.500" fill="none" stroke-linecap="round"/><path d="M8 25q14 9 28 0" stroke="#fff" stroke-width="2" fill="none"/>','<circle cx="14" cy="14" r="7" fill="#1D4ED8"/><path d="M2 38q0-15 12-15t12 15z" fill="#1D4ED8"/><circle cx="31" cy="17" r="6" fill="#FF5500"/><path d="M20 38q1-13 11-13t11 13z" fill="#FF5500"/>','<circle cx="22" cy="26" r="9.500" fill="#FF5500"/><path d="M22 5v7M6 13l5 5M38 13l-5 5M2 28h7M42 28h-7" stroke="#FF5500" stroke-width="3" stroke-linecap="round"/><path d="M2 34q10-5 20 0t20 0v8H2z" fill="#1D4ED8"/>'];
function ico(i){return'<svg class="ic" viewBox="0 0 44 44" width="44" height="44" aria-hidden="true">'+IC[i]+'</svg>'}
function hexa(b){return'<span class="hx" aria-hidden="true">'+b.map(function(v,i){return'<i class="'+(v?'y':'n')+'" style="animation-delay:'+(.35+i*.22)+'s"></i>'}).join('')+'</span>'}
var emStop=null,walk=0;
function show(g,shared){phase='done';tk++;st.hidden=true;$('.sk').disabled=false;var u=U[g.u-1],o=read(g),no=''+g.u+g.m+g.l,rs=$('.rs');
 if(!shared){var nm=g.ddi+'띠 '+g.age+'세';if(!fam.some(function(f){return f.k===g.lu.y+'-'+g.lu.m+'-'+g.lu.d}))fam.push({k:g.lu.y+'-'+g.lu.m+'-'+g.lu.d,n:nm,g:g})}
 rs.innerHTML=`
 <div class="em"><canvas aria-hidden="true"></canvas><div class="et"><p class="who">${shared?'친구가 보낸 괘':g.ddi+'띠 · 2027년 '+g.age+'세'}</p>${hexa(u.b)}<p class="no"><b>${no}</b>괘 · ${u.n}</p><p class="big">${o.ti[0]}</p></div></div>
 <div class="bd">
  <section class="rv"><h3>한 해 총운</h3><p class="lead">${o.ti[1]}</p><p>${u.t}</p><p>${L[g.l-1]}</p></section>
  <section class="rv"><h3>양이 걷는 열두 달</h3><p class="sm">달을 누르면 양이 걸어가요. 달은 음력이에요.</p>${chart(o)}<div class="mc" aria-live="polite"></div>
   <div class="ms">${o.mon.map(function(m,i){return'<button type="button" class="t'+m.ti+'" data-m="'+i+'" aria-pressed="false">'+(i+1)+'월</button>'}).join('')}</div><button type="button" class="ply">열두 달 이어 보기</button></section>
  <section class="rv"><h3>분야별 풀이</h3>${o.cat.map(function(c,i){return'<div class="ct">'+ico(i)+'<p class="cn"><b>'+c.n+'</b><span class="pt" role="img" aria-label="5점 가운데 '+c.s+'점">'+[1,2,3,4,5].map(function(k){return'<i class="'+(k<=c.s?'f':'')+'" style="transition-delay:'+k*70+'ms"></i>'}).join('')+'</span></p><p>'+c.t+'</p></div>'}).join('')}</section>
  <section class="rv two"><div><h3>하면 좋은 일</h3><ul>${u.g.map(function(x){return'<li>'+x+'</li>'}).join('')}</ul></div><div><h3>줄이면 좋은 일</h3><ul>${u.x.map(function(x){return'<li>'+x+'</li>'}).join('')}</ul></div></section>
  <section class="rv"><h3>올해의 행운</h3><dl class="lk"><div><dt>숫자</dt><dd>${o.num[0]}, ${o.num[1]}</dd></div><div><dt>방향</dt><dd>${u.dir}</dd></div><div><dt>시간</dt><dd>${TIME[g.l-1]}</dd></div><div><dt>물건</dt><dd>${ITEM[g.m-1]}</dd></div></dl>
   <a class="tr" href="https://www.aroundtool.com${u.p[1]}"${embed?' target="_blank" rel="noopener"':''}><canvas aria-hidden="true"></canvas><span>${u.n} 괘와 어울리는 여행지</span><b>${u.p[0]}</b><em>${u.p[2]}</em></a></section>
  <section class="ac">${shared?'<button type="button" class="go again">내 괘 뽑기</button>':'<button type="button" class="go shr">결과 보내기</button><button type="button" class="gh img">그림으로 저장</button><button type="button" class="gh again">다른 가족 괘 뽑기</button>'}
   ${fam.length>1&&!shared?'<div class="fm2"><p>함께 뽑은 괘</p>'+fam.map(function(f,i){return'<button type="button" data-f="'+i+'"'+(f.g===g||f.k===(g.lu.y+'-'+g.lu.m+'-'+g.lu.d)?' aria-current="true"':'')+'>'+f.n+' '+f.g.u+f.g.m+f.g.l+'괘</button>'}).join('')+'</div>':''}
   ${g.short?'<p class="sm">2027년 음력 '+g.lu.m+'월은 '+g.size+'일까지라 '+g.size+'일로 봤어요.</p>':''}<p class="sm">재미로 보는 운세예요. 풀이는 어라운드툴이 새로 쓴 글이에요.</p></section>
 </div>`;
 rs.hidden=false;if(emStop)emStop();emStop=emblem($('.em canvas'),g.u);(function(v){var r=v.getBoundingClientRect();if(!r.width)return;v.width=r.width*2;v.height=r.height*2;var c=v.getContext('2d');c.scale(2,2);var hh=r.width*1.05;c.translate(0,r.height-hh);scene(c,r.width,hh,g.u,3)})($('.tr canvas'));wire(o,g,no,u);
 if(!shared){rs.focus({preventScroll:true});var r=host.getBoundingClientRect();scrollTo({top:scrollY+r.top-(embed?0:76),behavior:'auto'})}
 var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.08});$$('.rv').forEach(function(x){still?x.classList.add('in'):io.observe(x)})}
var CW=600,CH=260;
function pts(o){var mx=Math.max.apply(0,o.raw),mn=Math.min.apply(0,o.raw);return o.raw.map(function(v,i){return[34+i*(CW-68)/11,212-(v-mn)/(mx-mn)*84]})}
function curve(p){var d='M'+p[0];for(var i=0;i<p.length-1;i++){var m=(p[i][0]+p[i+1][0])/2;d+=' C'+m+','+p[i][1]+' '+m+','+p[i+1][1]+' '+p[i+1]}return d}
function chart(o){var p=pts(o),d=curve([[-30,p[0][1]+14]].concat(p,[[CW+30,p[11][1]+10]])),bt=p[o.best],hl=p.map(function(q,i){return[q[0]+22,q[1]+30+(i%3)*9]});
 return'<div class="hill"><svg class="cv" viewBox="0 0 '+CW+' '+CH+'" role="img" aria-label="가장 좋은 달은 음력 '+(o.best+1)+'월, 살필 달은 음력 '+(o.low+1)+'월"><defs><linearGradient id="h0" x2="0" y2="1"><stop stop-color="#BFD0FF"/><stop offset="1" stop-color="#FFE9DD"/></linearGradient><linearGradient id="h1" x2="0" y2="1"><stop stop-color="#3E6BF0"/><stop offset="1" stop-color="#142B72"/></linearGradient><radialGradient id="h2"><stop stop-color="#FF8A45" stop-opacity=".7"/><stop offset="1" stop-color="#FF8A45" stop-opacity="0"/></radialGradient></defs><rect width="600" height="260" fill="url(#h0)"/>'
 +'<circle cx="'+bt[0]+'" cy="46" r="86" fill="url(#h2)"/><circle cx="'+bt[0]+'" cy="46" r="25" fill="#FF5500"/><g fill="#fff" opacity=".85"><path class="c1" d="M60 62q14-4 22-3a13 13 0 0124-7 17 17 0 0131 3q18 1 34 6-40 7-111 1z"/><path class="c2" d="M390 92q14-4 22-3a13 13 0 0124-7 17 17 0 0131 3q18 1 34 6-40 7-111 1z"/></g>'
 +'<path d="'+curve([[-30,120]].concat(hl.map(function(q){return[q[0],q[1]-46]}),[[640,140]]))+' L640,260 L-30,260Z" fill="#8FABFF" opacity=".75"/><path d="'+d+' L640,260 L-30,260Z" fill="url(#h1)"/><g fill="none" stroke="#DCE6FF" stroke-opacity=".32" stroke-width="2"><path d="'+d+'" transform="translate(0 16)"/><path d="'+d+'" transform="translate(0 32)"/><path d="'+d+'" transform="translate(0 48)"/></g><path class="ln" d="'+curve(p)+'" pathLength="1" fill="none" stroke="#fff" stroke-width="4.500" stroke-linecap="round"/>'
 +p.map(function(q,i){return'<circle cx="'+q[0]+'" cy="'+q[1]+'" r="'+(i===o.best?9:6.5)+'" fill="'+(i===o.best?'#FF5500':'#fff')+'" stroke="'+(i===o.best?'#fff':'#1D4ED8')+'" stroke-width="3.500"/>'}).join('')+'</svg><canvas class="sh" aria-hidden="true"></canvas></div>'}
function wire(o,g,no,u){var p=pts(o),path=$('.ln'),sc=$('.sh'),c=sc.getContext('2d'),cur=0,pos=0,goal=0,on=false,play=0,my=++walk,d=Math.min(devicePixelRatio||1,2);
 var len=path.getTotalLength(),at=p.map(function(q){var a=0,b=len;for(var i=0;i<22;i++){var m=(a+b)/2;path.getPointAtLength(m).x<q[0]?a=m:b=m}return a});
 function paint(t,w){var r=$('.cv').getBoundingClientRect(),k=r.width/CW;if(!k)return;if(sc.width!==Math.round(r.width*d)){sc.width=Math.round(r.width*d);sc.height=Math.round(r.height*d);sc.style.height=r.height+'px'}c.setTransform(d,0,0,d,0,0);c.clearRect(0,0,r.width,r.height);
  var q=path.getPointAtLength(pos),z=k<.75?.72:.95;c.save();c.translate(clamp(q.x*k,40*z,r.width-48*z),q.y*k-4*k);if(goal<pos)c.scale(-1,1);lightSheep(c,z,t,w);c.restore()}
 function lightSheep(c,z,t,w){c.save();c.shadowColor='rgba(13,27,62,.35)';c.shadowBlur=3;sheep(c,0,0,z,t,w);c.restore()}
 function run(n){if(my!==walk||!sc.isConnected)return;var df=goal-pos,mv=Math.abs(df)>.6;if(mv)pos+=still?df:Math.sign(df)*Math.min(Math.abs(df),Math.max(2.4,Math.abs(df)*.05));paint(n/1000,mv&&!still);if(mv)requestAnimationFrame(run);else{on=false;paint(1,false)}}
 function pick(i,u_){cur=i;goal=at[i];var m=o.mon[i],lm=LM[i];$('.mc').innerHTML='<p class="mh"><b>음력 '+(i+1)+'월</b><span>양력 '+lm[1]+'~'+lm[2]+'</span>'+(i===o.best?'<em>가장 좋은 달</em>':i===o.low?'<em class="lo">살필 달</em>':'')+'</p><p class="mt">'+m.t+'</p><p>'+m.d+'</p>';$$('.ms button').forEach(function(b,k){b.setAttribute('aria-pressed',k===i)});if(!on){on=true;requestAnimationFrame(run)}}
 $$('.ms button').forEach(function(b){b.addEventListener('click',function(){stop();pick(+b.dataset.m)})});
 $('.cv').addEventListener('click',function(e){stop();var r=this.getBoundingClientRect();pick(clamp(Math.round(((e.clientX-r.left)/r.width*CW-34)/((CW-68)/11)),0,11))});
 function stop(){clearInterval(play);play=0;$('.ply').textContent='열두 달 이어 보기'}
 $('.ply').addEventListener('click',function(){if(play)return stop();var i=0;pick(0);this.textContent='멈추기';play=setInterval(function(){if(my!==walk)return clearInterval(play);if(++i>11)return stop();pick(i)},2600)});
 pick(0);new ResizeObserver(function(){if(my===walk)paint(1,false)}).observe($('.cv'));
 $$('.again').forEach(function(b){b.addEventListener('click',function(){reset()})});
 $$('[data-f]').forEach(function(b){b.addEventListener('click',function(){show(fam[+b.dataset.f].g)})});
 var link='https://www.aroundtool.com/tojeong_bigyeol_2027.html#g='+no,txt='2027 토정비결 '+no+'괘 · '+u.n+'\n"'+o.ti[0]+'"\n'+o.ti[1];
 var s=$('.shr');if(s)s.addEventListener('click',function(){track('tojeong_share',{gua:no,way:'link'});var cp=function(){var ok=function(){s.textContent='링크를 복사했어요';setTimeout(function(){s.textContent='결과 보내기'},1800)},old=function(){var a=document.createElement('textarea');a.value=txt+'\n'+link;a.style.cssText='position:fixed;opacity:0';document.body.appendChild(a);a.select();try{document.execCommand('copy')}catch(e){}a.remove();ok()};navigator.clipboard?navigator.clipboard.writeText(txt+'\n'+link).then(ok,old):old()};
  if(navigator.share&&/Android|iPhone|iPad/i.test(navigator.userAgent))navigator.share({title:'2027 토정비결',text:txt,url:link}).catch(function(e){if(e.name!=='AbortError')cp()});else cp()});
 var im=$('.img');if(im)im.addEventListener('click',function(){track('tojeong_share',{gua:no,way:'image'});im.disabled=true;card(o,g,no,u).toBlob(function(b){im.disabled=false;var f=null;try{f=new File([b],'2027-토정비결-'+no+'괘.png',{type:'image/png'})}catch(e){}
  if(f&&navigator.canShare&&navigator.canShare({files:[f]})&&/Android|iPhone|iPad/i.test(navigator.userAgent)){navigator.share({files:[f]}).catch(function(){});return}
  var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='2027-토정비결-'+no+'괘.png';a.click();setTimeout(function(){URL.revokeObjectURL(a.href)},4e3)})})}
function reset(){walk++;if(emStop)emStop();$('.rs').hidden=true;st.hidden=false;phase='form';st.dataset.p='form';$('.rt').setAttribute('aria-hidden','true');inp.value='';echo();try{if(location.hash.indexOf('#g=')===0)history.replaceState(null,'',location.pathname+location.search)}catch(e){}size();kick();top_();inp.focus({preventScroll:true})}

function emblem(cv,u){var c=cv.getContext('2d'),run=true,w,h,a=0,v=true,t0=performance.now();function sz(){var r=cv.getBoundingClientRect(),d=Math.min(devicePixelRatio||1,2);w=r.width;h=r.height;cv.width=w*d;cv.height=h*d;c.setTransform(d,0,0,d,0,0)}
 function f(n){a=0;if(!run||!v||document.hidden)return;scene(c,w,h,u,still?3:Math.max(0,n-t0)/1000);if(!still)a=requestAnimationFrame(f)}function k(){if(!a)a=requestAnimationFrame(f)}sz();k();var ro=new ResizeObserver(function(){sz();k()});ro.observe(cv);var io=new IntersectionObserver(function(e){v=e[0].isIntersecting;if(v)k()});io.observe(cv);document.addEventListener('visibilitychange',k);return function(){run=false;ro.disconnect();io.disconnect();document.removeEventListener('visibilitychange',k)}}

/* ---------- 저장용 그림 ---------- */
function card(o,g,no,u){var cv=document.createElement('canvas'),c=cv.getContext('2d');cv.width=1080;cv.height=1350;c.save();c.scale(1.5,1.5);scene(c,720,900,g.u,3);c.restore();c.fillStyle='rgba(7,13,38,.42)';c.fillRect(0,0,1080,1350);
 var F='TJ,"Nanum Myeongjo",serif',S='"Pretendard Variable",Pretendard,"Apple SD Gothic Neo","Noto Sans KR",sans-serif';c.textAlign='center';c.fillStyle='#fff';c.font='700 40px '+S;c.fillText('2027 정미년 토정비결',540,120);
 u.b.forEach(function(b,i){c.fillStyle='#FF5500';var y=180+i*46;if(b)c.fillRect(440,y,200,24);else{c.fillRect(440,y,86,24);c.fillRect(554,y,86,24)}});
 c.fillStyle='#fff';c.font='700 150px '+F;c.fillText(no,540,470);c.font='600 40px '+S;c.fillText(u.n+' 괘 · '+u.key,540,535);
 function wrap(t,y,lh,mw){var l='',ws=t.split(' ');ws.forEach(function(q){if(c.measureText(l+' '+q).width>mw&&l){c.fillText(l,540,y);y+=lh;l=q}else l=l?l+' '+q:q});c.fillText(l,540,y);return y+lh}
 c.font='700 68px '+F;var y=wrap(o.ti[0],660,88,900);c.font='500 38px '+S;c.fillStyle='#DCE3FF';wrap(o.ti[1],y+4,54,860);
 c.fillStyle='rgba(255,255,255,.12)';c.beginPath();c.roundRect?c.roundRect(90,900,900,300,28):c.rect(90,900,900,300);c.fill();c.fillStyle='#fff';c.font='700 34px '+S;
 o.cat.forEach(function(k,i){var x=180+i*180;c.fillStyle='#fff';c.fillText(k.n,x,965);for(var j=0;j<5;j++){c.fillStyle=j<k.s?'#FF5500':'rgba(255,255,255,.25)';c.beginPath();c.arc(x-44+j*22,1000,8,0,7);c.fill()}});
 c.fillStyle='#fff';c.font='600 36px '+S;c.fillText('가장 좋은 달 음력 '+(o.best+1)+'월 · '+o.mon[o.best].t,540,1085);c.fillText('행운의 숫자 '+o.num.join(', ')+' · 방향 '+u.dir,540,1145);
 c.fillStyle='#DCE3FF';c.font='600 32px '+S;c.fillText('aroundtool.com · 재미로 보는 운세',540,1285);return cv}

/* 친구가 보낸 링크: 괘 번호만 들어 있고 생일은 없다 */
var hm=/^#g=([1-8])([1-6])([1-3])$/.exec(location.hash);if(hm)show({u:+hm[1],m:+hm[2],l:+hm[3]},true);

})();
