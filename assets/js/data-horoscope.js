/* 12星座データ & 運勢文テンプレート（オリジナル文章） */
window.ZODIAC = [
  { id: "aries", name: "おひつじ座", sym: "♈", range: "3/21〜4/19", from: [3, 21], el: "fire" },
  { id: "taurus", name: "おうし座", sym: "♉", range: "4/20〜5/20", from: [4, 20], el: "earth" },
  { id: "gemini", name: "ふたご座", sym: "♊", range: "5/21〜6/21", from: [5, 21], el: "air" },
  { id: "cancer", name: "かに座", sym: "♋", range: "6/22〜7/22", from: [6, 22], el: "water" },
  { id: "leo", name: "しし座", sym: "♌", range: "7/23〜8/22", from: [7, 23], el: "fire" },
  { id: "virgo", name: "おとめ座", sym: "♍", range: "8/23〜9/22", from: [8, 23], el: "earth" },
  { id: "libra", name: "てんびん座", sym: "♎", range: "9/23〜10/23", from: [9, 23], el: "air" },
  { id: "scorpio", name: "さそり座", sym: "♏", range: "10/24〜11/22", from: [10, 24], el: "water" },
  { id: "sagittarius", name: "いて座", sym: "♐", range: "11/23〜12/21", from: [11, 23], el: "fire" },
  { id: "capricorn", name: "やぎ座", sym: "♑", range: "12/22〜1/19", from: [12, 22], el: "earth" },
  { id: "aquarius", name: "みずがめ座", sym: "♒", range: "1/20〜2/18", from: [1, 20], el: "air" },
  { id: "pisces", name: "うお座", sym: "♓", range: "2/19〜3/20", from: [2, 19], el: "water" },
];

/** 月日 → 星座 */
window.zodiacOf = function (month, day) {
  // 開始日が v 以下で最も遅い星座。該当なし（1/1〜1/19）はやぎ座
  const v = month * 100 + day;
  let best = null;
  for (const z of window.ZODIAC) {
    const f = z.from[0] * 100 + z.from[1];
    if (f <= v && (!best || f > best.from[0] * 100 + best.from[1])) best = z;
  }
  return best || window.ZODIAC[9];
};

window.HORO_TEXT = {
  top: [
    "星の後押しが最高潮。ずっと迷っていたことに一歩踏み出すなら今日です。思い切った行動ほど良い結果につながります。",
    "周囲からの評価がぐっと上がる日。あなたの何気ない一言が、誰かの心を大きく動かすかもしれません。",
    "直感が冴えわたる一日。「なんとなく気になる」に従うと、思わぬ幸運に出会えそう。",
    "うれしい知らせが舞い込む予感。連絡はこまめにチェックしておきましょう。",
    "あなたの魅力が自然と輝く日。人が集まる場所に出かけると、運気がさらに加速します。",
    "努力してきたことが実を結びはじめるタイミング。自分をたくさん褒めてあげて。",
  ],
  mid: [
    "穏やかで安定した一日。いつものペースを守ることが、運気を味方につけるコツです。",
    "小さな発見が多い日。普段通らない道を選ぶと、ちょっとした幸運がありそう。",
    "人とのつながりがカギ。久しぶりの相手に連絡してみると、良い流れが生まれます。",
    "やるべきことを一つずつ片付けると、夕方以降に気持ちがすっと軽くなります。",
    "焦らず準備を整えるのに向いた日。今日の積み重ねが近いうちに花開きます。",
    "気分転換がラッキーアクション。好きな飲み物でひと息つく時間を大切に。",
  ],
  low: [
    "少しエネルギーが下がり気味。無理をせず、早めに休むことで明日の運気が回復します。",
    "言葉の行き違いに注意。大事なことは一度落ち着いてから伝えると◎。",
    "うっかりミスが起きやすい日。確認をひとつ増やすだけで、トラブルを防げます。",
    "今日は守りの日。新しいことより、身の回りを整えることに時間を使って。",
    "周りに流されやすい日。自分の本当の気持ちを、ノートに書き出してみましょう。",
    "ため息が出たら深呼吸。小さなご褒美を用意しておくと、気持ちが立て直せます。",
  ],
  love: [
    "笑顔で挨拶するだけで距離が縮まりそう。",
    "相手の話をじっくり聞くと、信頼がぐっと深まります。",
    "素直な気持ちを言葉にすると吉。",
    "ひとりの時間を楽しむ余裕が、魅力を引き上げます。",
    "身だしなみを少し整えると、視線が集まる予感。",
    "連絡の返事は焦らずに。自然体が一番です。",
  ],
  work: [
    "午前中に集中して取り組むと効率アップ。",
    "周りへの小さな気遣いが評価につながります。",
    "新しいアイデアはメモしておくと後で役立ちそう。",
    "スケジュールに余白を作るのが成功のコツ。",
    "苦手な作業ほど先に終わらせると吉。",
    "先輩や上司のアドバイスにヒントがあります。",
  ],
  money: [
    "衝動買いは一晩寝かせてから判断を。",
    "ポイントやクーポンの確認で得をしそう。",
    "自分への投資になる出費は吉。",
    "財布の中を整理すると金運アップ。",
    "人にごちそうすると、巡り巡って返ってきます。",
    "固定費を見直すと思わぬ節約につながりそう。",
  ],
  colors: ["ラベンダー", "ゴールド", "ミントグリーン", "ネイビー", "コーラルピンク", "ホワイト", "ワインレッド", "スカイブルー", "ベージュ", "シルバー", "オレンジ", "ブラック"],
  items: ["ハンカチ", "手鏡", "お気に入りのペン", "ハーブティー", "イヤホン", "リップクリーム", "腕時計", "文庫本", "キーホルダー", "チョコレート", "香水", "折りたたみ傘"],
};

/** その日の12星座ランキング（日付ごとに固定） */
window.dailyRanking = function (dateKey) {
  return Fortune.shuffle(window.ZODIAC, Fortune.rng("rank-" + dateKey));
};

/** 星座ごとの詳細運勢（順位に応じてトーンを変える） */
window.dailyReading = function (sign, dateKey) {
  const rank = window.dailyRanking(dateKey).findIndex((z) => z.id === sign.id) + 1;
  const r = Fortune.rng(dateKey + "-" + sign.id);
  const T = window.HORO_TEXT;
  const tier = rank <= 3 ? "top" : rank <= 9 ? "mid" : "low";
  const total = rank <= 3 ? 5 : rank <= 6 ? 4 : rank <= 9 ? 3 : 2;
  const sc = () => Math.max(1, Math.min(5, total + Math.floor(r() * 3) - 1));
  return {
    rank,
    total,
    love: sc(),
    work: sc(),
    money: sc(),
    message: Fortune.pick(T[tier], r),
    loveText: Fortune.pick(T.love, r),
    workText: Fortune.pick(T.work, r),
    moneyText: Fortune.pick(T.money, r),
    color: Fortune.pick(T.colors, r),
    item: Fortune.pick(T.items, r),
    number: 1 + Math.floor(r() * 9),
  };
};
