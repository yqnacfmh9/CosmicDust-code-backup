using System.Collections;
using System.IO;
using BepInEx;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace BulletinMod
{
    [BepInPlugin("com.yourname.bulletin", "BulletinTip_Integrated", "1.0.0")]
    public class BulletinPlugin : BaseUnityPlugin
    {
        private static GameObject _host;

        private void Awake()
        {
            // 僅建立一次宿主物件，常駐於場景
            if (_host == null)
            {
                _host = new GameObject("BulletinTip_Integrated_Host");
                DontDestroyOnLoad(_host);
                _host.AddComponent<BulletinTip_Integrated>();
            }
        }
    }

    /// <summary>
    /// 公告視窗 + 內建短暫浮現提示（Toast-like）
    /// 遊戲啟動時若未達上限會顯示公告；關閉時在畫面底部浮現提示。
    /// </summary>
    public class BulletinTip_Integrated : MonoBehaviour
    {
        [Header("顯示與次數控制")]
        [Tooltip("調整此版本字串以啟動新一輪顯示（從 0 次重新計數）")]
        public string BulletinVersion = "2026.02.01.01";

        [Tooltip("每個版本最多顯示幾次")]
        [Range(1, 9)]
        public int ShowLimitPerVersion = 1;

        [Header("公告內容")]
        [TextArea(8, 40)]
        public string BulletinText =
@"【梦境+招募Boss+比武大会+秘籍永久+加战斗回合】

最新版本v1.14.2(2月1日20：30)

更新内容=>

独闯江湖模式：（独闯江湖剧情还未开放，请先体验梦境功能，到豪猪寨选择梦境显化，进入何猛的梦境。）

1.可自选角色外型

2.进入豪猪寨的梦境，选择梦境显化，进入某人的梦境，击败他，取而代之，体验他的人生。

- 玩得开心可到steam工坊点赞留言。

介绍：
1.梦境:剧情回顾，回到之前的时间线，做出相异的选择，不留遗憾，地点在豪猪寨。

2.幽魂魔尊传承：在虎苇地的祭天祠可邂逅传承，召唤不同鬼魂协助作战，召唤的鬼魂可自动成长，有独立的作战ai，会自主攻击丶治疗丶撤退

3.招募Boss:覆灭豪猪长垄後，可招募何猛，有相关剧情；；完成龙湾绿帽结局，可招募东方骤雨。

4.演武堂切磋：常驻练等丶测试技能和角色强度丶队伍搭配，在虎苇地的祭天祠可设定切磋後是否治疗。

5.比武大会:在酒香亭可参与，只有比武太无趣，跟着下注是王道。

6.梦境显化：进入某人的梦境，击败他，取而代之，体验他的人生。

7.所有秘籍不消耗(秘籍是门派的底蕴，岂能弟子阅览後就消失)

8.战斗回合999：按键F9开启/关闭

9.上阵次数无限：按键F10开启/关闭

作者：市井凡人，感谢支持！";

        // 與舊版相容（僅記錄版本字串）
        private const string PLAYER_PREFS_KEY_LEGACY = "bulletin_seen_version";
        private static string CountKey(string version) => $"bulletin_seen_count_{version}";

        // 單執行期只顯示一次（避免重複）
        private static bool s_shownThisSession = false;
        private static GameObject s_panelGO = null;

        private bool _pendingShow;
        private bool _uiShown;
        private bool _showRoutineStarted;

        private void Start()
        {
            if (s_shownThisSession) return;

            if (ShowLimitPerVersion <= 0) ShowLimitPerVersion = 1; // 保底
            _pendingShow = ShouldShowCurrentBulletin();

            if (!_pendingShow) return;
            if (s_panelGO != null) return;

            if (!_showRoutineStarted)
            {
                _showRoutineStarted = true;
                StartCoroutine(ShowWhenUiReady());
            }
        }

        private void Update()
        {
            if (s_panelGO == null) return;

            if (UnityEngine.Input.GetKeyDown(KeyCode.Escape))
            {
                CloseAndAcknowledge(BulletinVersion);
            }
        }

        // 等待 1~2 幀，避開初始化競態
        private IEnumerator ShowWhenUiReady()
        {
            yield return null;
            yield return null;
            yield return new WaitForSeconds(0.2f);

            if (s_shownThisSession || s_panelGO != null) yield break;

            if (_pendingShow && !_uiShown)
            {
                _uiShown = true;
                _pendingShow = false;
                s_shownThisSession = true;
                ShowBulletinWindow(BulletinText, BulletinVersion);
            }
        }

        // ====== 顯示條件：未達上限才顯示 ======
        private bool ShouldShowCurrentBulletin()
        {
            if (string.IsNullOrEmpty(BulletinVersion)) return false;

            int count = PlayerPrefs.GetInt(CountKey(BulletinVersion), -1);

            // 與舊版相容：legacy key 代表曾顯示過一次
            if (count < 0)
            {
                string legacy = PlayerPrefs.GetString(PLAYER_PREFS_KEY_LEGACY, string.Empty);
                if (string.Equals(legacy, BulletinVersion, System.StringComparison.Ordinal))
                {
                    count = 1;
                }
                else
                {
                    count = 0;
                }
                PlayerPrefs.SetInt(CountKey(BulletinVersion), count);
                PlayerPrefs.Save();
            }

            // 檔案備援（可選）
            if (count == 0)
            {
                try
                {
                    var path = Path.Combine(Application.persistentDataPath, "bulletin_seen_version.txt");
                    if (File.Exists(path))
                    {
                        var content = File.ReadAllText(path).Trim();
                        if (string.Equals(content, BulletinVersion, System.StringComparison.Ordinal))
                        {
                            count = 1;
                            PlayerPrefs.SetInt(CountKey(BulletinVersion), count);
                            PlayerPrefs.Save();
                        }
                    }
                }
                catch { /* 忽略 IO 例外 */ }
            }

            return count < ShowLimitPerVersion;
        }

        // ====== 記錄一次顯示 ======
        private void MarkShownOnce(string version)
        {
            string key = CountKey(version);
            int count = PlayerPrefs.GetInt(key, 0);
            count = Mathf.Clamp(count + 1, 0, ShowLimitPerVersion);
            PlayerPrefs.SetInt(key, count);

            // 同步寫 legacy key（相容性，無副作用）
            PlayerPrefs.SetString(PLAYER_PREFS_KEY_LEGACY, version);
            PlayerPrefs.Save();

            // 檔案備援（可選）
            try
            {
                var path = Path.Combine(Application.persistentDataPath, "bulletin_seen_version.txt");
                File.WriteAllText(path, version);
            }
            catch { /* 忽略 IO 例外 */ }
        }

        // ====== 關閉流程（已知悉 / 右上角 X / ESC） ======
        private void CloseAndAcknowledge(string version)
        {
            MarkShownOnce(version);

            if (s_panelGO != null)
            {
                Destroy(s_panelGO);
                s_panelGO = null;
            }

            int shown = PlayerPrefs.GetInt(CountKey(version), 0);
            if (shown >= ShowLimitPerVersion)
                UnityBuiltInToast.Show("下次更新才會顯示公告。", 2.2f);
            else
                UnityBuiltInToast.Show($"本公告已顯示 {shown}/{ShowLimitPerVersion} 次，下次進入遊戲再顯示最後一次。", 3.2f);
        }

        // === Canvas 縮放係數（對齊 Unity 的 ScaleWithScreenSize 演算法） ===
        private static float GetCanvasScaleFactor(CanvasScaler scaler)
        {
            var refRes = scaler.referenceResolution;
            if (refRes.x <= 0 || refRes.y <= 0) return 1f;

            float logWidth = Mathf.Log(Screen.width / refRes.x, 2f);
            float logHeight = Mathf.Log(Screen.height / refRes.y, 2f);
            float logWeighted = Mathf.Lerp(logWidth, logHeight, scaler.matchWidthOrHeight);
            return Mathf.Pow(2f, logWeighted);
        }

        /// <summary>
        /// 顯示公告視窗（UGUI 自適應＋可捲動）
        /// </summary>
        private void ShowBulletinWindow(string text, string version)
        {
            // 確保有 EventSystem
            if (EventSystem.current == null)
            {
                var esGO = new GameObject("EventSystem");
                esGO.AddComponent<EventSystem>();
                esGO.AddComponent<StandaloneInputModule>();
                DontDestroyOnLoad(esGO);
            }

            // Canvas + Scaler
            s_panelGO = new GameObject("ModBulletinPanel");
            DontDestroyOnLoad(s_panelGO);

            var canvas = s_panelGO.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 9999;

            var scaler = s_panelGO.AddComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1920, 1080);
            scaler.matchWidthOrHeight = 0.5f;

            s_panelGO.AddComponent<GraphicRaycaster>();

            // 半透明背景
            var bgGO = new GameObject("BG");
            bgGO.transform.SetParent(s_panelGO.transform, false);
            var bgImg = bgGO.AddComponent<Image>();
            bgImg.color = new Color(0, 0, 0, 0.6f);
            var bgRect = bgGO.GetComponent<RectTransform>();
            bgRect.anchorMin = Vector2.zero; bgRect.anchorMax = Vector2.one;
            bgRect.offsetMin = Vector2.zero; bgRect.offsetMax = Vector2.zero;

            // Panel 尺寸計算（以 Canvas 虛擬座標）
            float scale = GetCanvasScaleFactor(scaler);
            float vw = Screen.width / scale;
            float vh = Screen.height / scale;

            float panelMinW = 560f, panelMaxW = 960f;
            float panelMinH = 360f, panelMaxRatio = 0.8f;

            float panelW = Mathf.Clamp(vw * 0.58f, panelMinW, panelMaxW);
            float panelH = Mathf.Clamp(vh * 0.62f, panelMinH, vh * panelMaxRatio);

            // Panel 容器
            var panelGO = new GameObject("Panel");
            panelGO.transform.SetParent(s_panelGO.transform, false);
            var panelImg = panelGO.AddComponent<Image>();
            panelImg.color = new Color(0.13f, 0.13f, 0.13f, 0.95f);
            var panelRect = panelGO.GetComponent<RectTransform>();
            panelRect.sizeDelta = new Vector2(panelW, panelH);
            panelRect.anchorMin = new Vector2(0.5f, 0.5f);
            panelRect.anchorMax = new Vector2(0.5f, 0.5f);
            panelRect.pivot = new Vector2(0.5f, 0.5f);
            panelRect.anchoredPosition = Vector2.zero;

            // 佈局參數（虛擬座標）
            float margin = 24f;
            float titleHeight = 56f;
            float buttonHeight = 44f;
            float spacing = 12f;

            // 字級縮放（4K 可讀性）
            float fontScale = Mathf.Clamp(scale, 1f, 1.5f);
            var defaultFont = Resources.GetBuiltinResource<Font>("Arial.ttf");

            // 標題
            var titleGO = new GameObject("Title");
            titleGO.transform.SetParent(panelGO.transform, false);
            var titleText = titleGO.AddComponent<Text>();
            titleText.text = "模組更新公告";
            titleText.alignment = TextAnchor.MiddleCenter;
            titleText.color = Color.white;
            titleText.font = defaultFont;
            titleText.fontSize = Mathf.RoundToInt(28 * fontScale);
            titleText.supportRichText = true;

            var titleRect = titleGO.GetComponent<RectTransform>();
            titleRect.anchorMin = new Vector2(0.5f, 1f);
            titleRect.anchorMax = new Vector2(0.5f, 1f);
            titleRect.pivot = new Vector2(0.5f, 1f);
            titleRect.sizeDelta = new Vector2(panelW - margin * 2f, titleHeight);
            titleRect.anchoredPosition = new Vector2(0, -margin);

            // 右上角關閉（✕）
            {
                var closeGO = new GameObject("CloseButton");
                closeGO.transform.SetParent(panelGO.transform, false);

                var closeImg = closeGO.AddComponent<Image>();
                closeImg.color = new Color(1f, 0f, 0f, 0.15f);

                var closeBtn = closeGO.AddComponent<Button>();

                var closeTextGO = new GameObject("Text");
                closeTextGO.transform.SetParent(closeGO.transform, false);
                var closeText = closeTextGO.AddComponent<Text>();
                closeText.text = "✕";
                closeText.alignment = TextAnchor.MiddleCenter;
                closeText.color = new Color(1f, 0.3f, 0.3f, 1f);
                closeText.font = defaultFont;
                closeText.fontSize = Mathf.RoundToInt(24 * fontScale);

                var closeTextRect = closeTextGO.GetComponent<RectTransform>();
                closeTextRect.anchorMin = Vector2.zero; closeTextRect.anchorMax = Vector2.one;
                closeTextRect.offsetMin = Vector2.zero; closeTextRect.offsetMax = Vector2.zero;

                var closeRect = closeGO.GetComponent<RectTransform>();
                closeRect.sizeDelta = new Vector2(36, 36);
                closeRect.anchorMin = new Vector2(1f, 1f);
                closeRect.anchorMax = new Vector2(1f, 1f);
                closeRect.pivot = new Vector2(1f, 1f);
                closeRect.anchoredPosition = new Vector2(-margin * 0.6f, -margin * 0.6f);

                var colors = closeBtn.colors;
                colors.normalColor = new Color(1f, 0f, 0f, 0.15f);
                colors.highlightedColor = new Color(1f, 0f, 0f, 0.25f);
                colors.pressedColor = new Color(1f, 0f, 0f, 0.35f);
                colors.selectedColor = colors.normalColor;
                colors.disabledColor = new Color(1f, 0f, 0f, 0.05f);
                closeBtn.colors = colors;

                closeBtn.onClick.AddListener(() => CloseAndAcknowledge(version));
            }

            // ScrollView
            var scrollGO = new GameObject("ScrollView");
            scrollGO.transform.SetParent(panelGO.transform, false);
            var scrollRT = scrollGO.AddComponent<RectTransform>();
            scrollRT.anchorMin = new Vector2(0f, 0f);
            scrollRT.anchorMax = new Vector2(1f, 1f);
            scrollRT.pivot = new Vector2(0.5f, 0.5f);

            float topMargin = margin + titleHeight + spacing;
            float bottomMargin = margin + buttonHeight + spacing;
            scrollRT.offsetMin = new Vector2(margin, bottomMargin);
            scrollRT.offsetMax = new Vector2(-margin, -topMargin);

            var scrollRect = scrollGO.AddComponent<ScrollRect>();
            scrollRect.horizontal = false;
            scrollRect.vertical = true;
            scrollRect.movementType = ScrollRect.MovementType.Clamped;

            // Viewport + 遮罩
            var viewportGO = new GameObject("Viewport");
            viewportGO.transform.SetParent(scrollGO.transform, false);
            var viewportRT = viewportGO.AddComponent<RectTransform>();
            viewportRT.anchorMin = Vector2.zero; viewportRT.anchorMax = Vector2.one;
            viewportRT.offsetMin = Vector2.zero; viewportRT.offsetMax = Vector2.zero;

            var viewportImg = viewportGO.AddComponent<Image>();
            viewportImg.color = new Color(0, 0, 0, 0);
            viewportGO.AddComponent<RectMask2D>();

            // Content（文字）
            var contentGO = new GameObject("Content");
            contentGO.transform.SetParent(viewportGO.transform, false);
            var contentRT = contentGO.AddComponent<RectTransform>();
            contentRT.anchorMin = new Vector2(0, 1);
            contentRT.anchorMax = new Vector2(1, 1);
            contentRT.pivot = new Vector2(0, 1);
            contentRT.anchoredPosition = Vector2.zero;
            contentRT.sizeDelta = new Vector2(0, 0);

            var contentText = contentGO.AddComponent<Text>();
            contentText.text = text;
            contentText.alignment = TextAnchor.UpperLeft;
            contentText.color = new Color(0.9f, 0.9f, 0.9f, 1f);
            contentText.font = defaultFont;
            contentText.fontSize = Mathf.RoundToInt(18 * fontScale);
            contentText.horizontalOverflow = HorizontalWrapMode.Wrap;
            contentText.verticalOverflow = VerticalWrapMode.Truncate;
            contentText.supportRichText = true;
            contentText.raycastTarget = false;

            var fitter = contentGO.AddComponent<ContentSizeFitter>();
            fitter.horizontalFit = ContentSizeFitter.FitMode.Unconstrained;
            fitter.verticalFit = ContentSizeFitter.FitMode.PreferredSize;

            scrollRect.viewport = viewportRT;
            scrollRect.content = contentRT;

            // 「已知悉」按鈕
            var btnGO = new GameObject("OkButton");
            btnGO.transform.SetParent(panelGO.transform, false);
            var btnImg = btnGO.AddComponent<Image>();
            btnImg.color = new Color(0.25f, 0.6f, 1f, 1f);
            var btn = btnGO.AddComponent<Button>();
            var btnRect = btnGO.GetComponent<RectTransform>();
            btnRect.sizeDelta = new Vector2(160, 44);
            btnRect.anchorMin = new Vector2(0.5f, 0);
            btnRect.anchorMax = new Vector2(0.5f, 0);
            btnRect.pivot = new Vector2(0.5f, 0);
            btnRect.anchoredPosition = new Vector2(0, 24f);

            var btnTextGO = new GameObject("Text");
            btnTextGO.transform.SetParent(btnGO.transform, false);
            var btnText = btnTextGO.AddComponent<Text>();
            btnText.text = "已知悉";
            btnText.alignment = TextAnchor.MiddleCenter;
            btnText.color = Color.white;
            btnText.font = defaultFont;
            btnText.fontSize = Mathf.RoundToInt(20 * fontScale);

            var btnTextRect = btnTextGO.GetComponent<RectTransform>();
            btnTextRect.anchorMin = Vector2.zero; btnTextRect.anchorMax = Vector2.one;
            btnTextRect.offsetMin = Vector2.zero; btnTextRect.offsetMax = Vector2.zero;

            // 立即刷新一次版面，讓 ScrollRect 停在頂部
            Canvas.ForceUpdateCanvases();
            scrollRect.verticalNormalizedPosition = 1f;
            Canvas.ForceUpdateCanvases();

            btn.onClick.AddListener(() => CloseAndAcknowledge(version));
        }

        // ========= 內建短暫浮現提示（Toast-like） =========
        private static class UnityBuiltInToast
        {
            private static GameObject s_canvasRoot;
            private static MonoBehaviour s_host;

            public static void Show(string msg, float duration = 2f)
            {
                if (string.IsNullOrWhiteSpace(msg)) return;
                EnsureHost();
                s_host.StartCoroutine(ToastRoutine(msg, Mathf.Max(0.4f, duration)));
            }

            private static void EnsureHost()
            {
                if (s_canvasRoot != null && s_host != null) return;

                s_canvasRoot = GameObject.Find("BuiltInToastCanvas");
                if (s_canvasRoot == null)
                {
                    s_canvasRoot = new GameObject("BuiltInToastCanvas");
                    UnityEngine.Object.DontDestroyOnLoad(s_canvasRoot);

                    var canvas = s_canvasRoot.AddComponent<Canvas>();
                    canvas.renderMode = RenderMode.ScreenSpaceOverlay;
                    canvas.sortingOrder = 10000;

                    var scaler = s_canvasRoot.AddComponent<CanvasScaler>();
                    scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
                    scaler.referenceResolution = new Vector2(1920, 1080);
                    scaler.matchWidthOrHeight = 0.5f;

                    s_canvasRoot.AddComponent<GraphicRaycaster>();
                }

                s_host = s_canvasRoot.GetComponent<ToastHost>();
                if (s_host == null) s_host = s_canvasRoot.AddComponent<ToastHost>();
            }

            private static IEnumerator ToastRoutine(string msg, float duration)
            {
                var toastGO = new GameObject("ToastItem");
                toastGO.transform.SetParent(s_canvasRoot.transform, false);

                var bgImg = toastGO.AddComponent<Image>();
                bgImg.color = new Color(0f, 0f, 0f, 0.82f);

                var cg = toastGO.AddComponent<CanvasGroup>();
                cg.alpha = 0f;

                var bgRT = toastGO.GetComponent<RectTransform>();
                bgRT.anchorMin = new Vector2(0.5f, 0f);
                bgRT.anchorMax = new Vector2(0.5f, 0f);
                bgRT.pivot = new Vector2(0.5f, 0.5f);
                bgRT.anchoredPosition = new Vector2(0, 120f);
                bgRT.sizeDelta = new Vector2(400, 60);

                var textGO = new GameObject("Text");
                textGO.transform.SetParent(toastGO.transform, false);
                var txt = textGO.AddComponent<Text>();
                txt.text = msg;
                txt.alignment = TextAnchor.MiddleCenter;
                txt.color = Color.white;
                txt.supportRichText = true;
                txt.font = Resources.GetBuiltinResource<Font>("Arial.ttf");
                txt.fontSize = 22;

                var txtRT = textGO.GetComponent<RectTransform>();
                txtRT.anchorMin = Vector2.zero;
                txtRT.anchorMax = Vector2.one;
                txtRT.offsetMin = new Vector2(24, 12);
                txtRT.offsetMax = new Vector2(-24, -12);

                Canvas.ForceUpdateCanvases();
                float maxWidth = 720f;
                float preferredWidth = Mathf.Min(txt.preferredWidth + 48f, maxWidth);
                bgRT.sizeDelta = new Vector2(preferredWidth, 1);
                Canvas.ForceUpdateCanvases();
                float preferredHeight = Mathf.Max(48f, txt.preferredHeight + 24f);
                bgRT.sizeDelta = new Vector2(preferredWidth, preferredHeight);

                float fadeIn = 0.18f;
                float fadeOut = 0.25f;

                float t = 0f;
                while (t < fadeIn)
                {
                    t += Time.deltaTime;
                    cg.alpha = Mathf.SmoothStep(0f, 1f, t / fadeIn);
                    yield return null;
                }
                cg.alpha = 1f;

                yield return new WaitForSeconds(duration);

                t = 0f;
                while (t < fadeOut)
                {
                    t += Time.deltaTime;
                    cg.alpha = Mathf.SmoothStep(1f, 0f, t / fadeOut);
                    yield return null;
                }
                cg.alpha = 0f;

                UnityEngine.Object.Destroy(toastGO);
            }

            private class ToastHost : MonoBehaviour { }
        }
    }
}