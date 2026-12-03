/**
 * サイト設定（収益化まわりはすべてここで管理）
 * ------------------------------------------------------------
 * 公開前に以下を書き換えてください:
 *  1. SITE_URL         … 公開URL（シェア文・OGPに使用）
 *  2. ADSENSE_CLIENT   … Google AdSense の ca-pub-XXXX（審査通過後）
 *  3. AFFILIATES       … A8.net / もしもアフィリエイト等で取得したリンク
 */
window.SITE_CONFIG = {
  SITE_NAME: "星読みの小部屋",
  SITE_URL: "https://example.com/",

  // AdSense 審査通過後に "ca-pub-xxxxxxxxxxxxxxxx" を設定。空なら広告枠はプレースホルダ表示（本番では非表示）
  ADSENSE_CLIENT: "",
  // 広告枠ごとのスロットID（AdSense管理画面で発行）
  AD_SLOTS: { top: "", middle: "", bottom: "" },
  // true にすると未設定の広告枠を点線で表示（レイアウト確認用）
  SHOW_AD_PLACEHOLDERS: false,

  /**
   * アフィリエイト導線。占い結果の直後（最も関心が高いタイミング）に表示されます。
   * url が空のものは表示されません。
   * 例: 電話占い・チャット占いの無料登録案件は1件 数千円の成果報酬が一般的。
   */
  AFFILIATES: [
    {
      id: "phone",
      label: "PR",
      title: "プロの占い師にじっくり相談してみる",
      text: "初回無料ポイント付きの電話占い。恋愛・復縁・仕事の悩みを本格鑑定。",
      cta: "無料で鑑定してもらう",
      url: "",
      tags: ["love", "general", "work"],
    },
    {
      id: "chat",
      label: "PR",
      title: "電話が苦手ならチャット占い",
      text: "文字だけで気軽に相談。夜中でもすぐつながる人気占い師多数。",
      cta: "チャットで相談する",
      url: "",
      tags: ["love", "general"],
    },
    {
      id: "stone",
      label: "PR",
      title: "今日のラッキーカラーのパワーストーン",
      text: "運気を後押しするお守りアクセサリー。",
      cta: "パワーストーンを見る",
      url: "",
      tags: ["money", "general"],
    },
  ],
};
