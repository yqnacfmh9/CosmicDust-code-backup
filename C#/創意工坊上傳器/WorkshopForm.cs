using System;
using System.Collections.Generic;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading;
using System.Windows.Forms;
using Steamworks;

namespace WorkshopUploader
{
    public class WorkshopForm : Form
    {
        private GroupBox groupBoxApp;
        private Label labelAppId;
        private TextBox textBoxAppId;
        private Button buttonApplyAppId;
        private Label labelGameNameCaption;
        private Label labelGameNameValue;
        private Label labelSteamStatusCaption;
        private Label labelSteamStatusValue;

        private Label labelList;
        private ListBox listBoxMod;
        private Button buttonNew;
        private Button buttonEdit;

        private System.Windows.Forms.Timer steamCallbackTimer;
        private System.Windows.Forms.Timer lookupDebounceTimer;

        private readonly List<SteamWorkshopItem> _modItems = new List<SteamWorkshopItem>();
        private bool _steamInitialized = false;
        private int _lookupVersion = 0;

        public WorkshopForm()
        {
            InitializeComponent();
        }

        private void InitializeComponent()
        {
            this.Text = "Steam 創意工坊上傳器";
            this.ClientSize = new Size(460, 480);
            this.FormBorderStyle = FormBorderStyle.FixedSingle;
            this.MaximizeBox = false;
            this.StartPosition = FormStartPosition.CenterScreen;
            this.Font = new Font("Microsoft JhengHei UI", 9F, FontStyle.Regular);

            // 上方 Steam AppID 與遊戲資訊區塊
            groupBoxApp = new GroupBox
            {
                Text = "目標遊戲設定",
                Location = new Point(14, 12),
                Size = new Size(432, 114)
            };

            labelAppId = new Label
            {
                Text = "steam_appid：",
                Location = new Point(12, 26),
                AutoSize = true
            };

            textBoxAppId = new TextBox
            {
                Location = new Point(108, 23),
                Size = new Size(200, 24)
            };
            textBoxAppId.TextChanged += TextBoxAppId_TextChanged;
            textBoxAppId.KeyDown += TextBoxAppId_KeyDown;

            buttonApplyAppId = new Button
            {
                Text = "套用連線",
                Location = new Point(316, 22),
                Size = new Size(102, 26),
                UseVisualStyleBackColor = true
            };
            buttonApplyAppId.Click += ButtonApplyAppId_Click;

            labelGameNameCaption = new Label
            {
                Text = "遊戲名稱：",
                Location = new Point(12, 58),
                AutoSize = true
            };

            labelGameNameValue = new Label
            {
                Text = "（尚未輸入）",
                Location = new Point(108, 58),
                Size = new Size(310, 20),
                AutoEllipsis = true,
                ForeColor = Color.FromArgb(0, 90, 160)
            };

            labelSteamStatusCaption = new Label
            {
                Text = "連線狀態：",
                Location = new Point(12, 84),
                AutoSize = true
            };

            labelSteamStatusValue = new Label
            {
                Text = "未連線",
                Location = new Point(108, 84),
                Size = new Size(310, 20),
                AutoEllipsis = true,
                ForeColor = Color.Firebrick
            };

            groupBoxApp.Controls.AddRange(new Control[]
            {
                labelAppId, textBoxAppId, buttonApplyAppId,
                labelGameNameCaption, labelGameNameValue,
                labelSteamStatusCaption, labelSteamStatusValue
            });

            // 中間工作坊清單
            labelList = new Label
            {
                Text = "你上傳的工作坊：",
                Location = new Point(14, 138),
                AutoSize = true
            };

            listBoxMod = new ListBox
            {
                Location = new Point(14, 162),
                Size = new Size(432, 254),
                FormattingEnabled = true
            };
            listBoxMod.SelectedIndexChanged += ListBoxMod_SelectedIndexChanged;
            listBoxMod.DoubleClick += ButtonEdit_Click;

            // 底部按鈕
            buttonNew = new Button
            {
                Text = "新建",
                Location = new Point(14, 428),
                Size = new Size(124, 36),
                Enabled = false,
                UseVisualStyleBackColor = true
            };
            buttonNew.Click += ButtonNew_Click;

            buttonEdit = new Button
            {
                Text = "編輯",
                Location = new Point(322, 428),
                Size = new Size(124, 36),
                Enabled = false,
                UseVisualStyleBackColor = true
            };
            buttonEdit.Click += ButtonEdit_Click;

            this.Controls.AddRange(new Control[]
            {
                groupBoxApp,
                labelList,
                listBoxMod,
                buttonNew,
                buttonEdit
            });

            steamCallbackTimer = new System.Windows.Forms.Timer { Interval = 100 };
            steamCallbackTimer.Tick += (s, e) =>
            {
                if (_steamInitialized)
                {
                    SteamAPI.RunCallbacks();
                }
            };

            lookupDebounceTimer = new System.Windows.Forms.Timer { Interval = 450 };
            lookupDebounceTimer.Tick += LookupDebounceTimer_Tick;

            this.Load += WorkshopForm_Load;
            this.FormClosing += WorkshopForm_FormClosing;
        }

        private void WorkshopForm_Load(object sender, EventArgs e)
        {
            LoadLocalModFiles();

            // 啟動時自動讀取 steam_appid.txt
            string appIdFile = Path.Combine(Application.StartupPath, "steam_appid.txt");
            if (File.Exists(appIdFile))
            {
                try
                {
                    string savedId = File.ReadAllText(appIdFile, Encoding.UTF8).Trim();
                    if (!string.IsNullOrEmpty(savedId))
                    {
                        textBoxAppId.Text = savedId;
                        lookupDebounceTimer.Stop();
                        StartGameNameLookup(savedId);
                        ConnectSteamWithAppId(savedId, false);
                        return;
                    }
                }
                catch { }
            }

            UpdateSteamUiState(false, "請輸入 steam_appid 並點擊「套用連線」");
        }

        private void WorkshopForm_FormClosing(object sender, FormClosingEventArgs e)
        {
            if (lookupDebounceTimer != null)
            {
                lookupDebounceTimer.Stop();
                lookupDebounceTimer.Dispose();
            }

            if (steamCallbackTimer != null)
            {
                steamCallbackTimer.Stop();
                steamCallbackTimer.Dispose();
            }

            if (_steamInitialized)
            {
                try
                {
                    SteamAPI.Shutdown();
                }
                catch { }
                _steamInitialized = false;
            }
        }

        private void TextBoxAppId_TextChanged(object sender, EventArgs e)
        {
            lookupDebounceTimer.Stop();
            string raw = textBoxAppId.Text.Trim();
            if (string.IsNullOrEmpty(raw))
            {
                labelGameNameValue.Text = "（尚未輸入）";
                labelGameNameValue.ForeColor = SystemColors.GrayText;
                return;
            }

            uint appId;
            if (!uint.TryParse(raw, out appId) || appId == 0)
            {
                labelGameNameValue.Text = "（請輸入有效的數字 AppID）";
                labelGameNameValue.ForeColor = Color.Firebrick;
                return;
            }

            labelGameNameValue.Text = "查詢遊戲名稱中...";
            labelGameNameValue.ForeColor = SystemColors.GrayText;
            lookupDebounceTimer.Start();
        }

        private void TextBoxAppId_KeyDown(object sender, KeyEventArgs e)
        {
            if (e.KeyCode == Keys.Enter)
            {
                e.SuppressKeyPress = true;
                ApplyAppIdFromInput();
            }
        }

        private void LookupDebounceTimer_Tick(object sender, EventArgs e)
        {
            lookupDebounceTimer.Stop();
            StartGameNameLookup(textBoxAppId.Text.Trim());
        }

        private void ButtonApplyAppId_Click(object sender, EventArgs e)
        {
            ApplyAppIdFromInput();
        }

        private void ApplyAppIdFromInput()
        {
            string raw = textBoxAppId.Text.Trim();
            uint appId;
            if (!uint.TryParse(raw, out appId) || appId == 0)
            {
                MessageBox.Show("請輸入有效的正整數 steam_appid。", "通知", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }

            lookupDebounceTimer.Stop();
            StartGameNameLookup(raw);
            ConnectSteamWithAppId(raw, true);
        }

        private void StartGameNameLookup(string appIdText)
        {
            uint appId;
            if (!uint.TryParse(appIdText, out appId) || appId == 0)
            {
                return;
            }

            int currentVersion = Interlocked.Increment(ref _lookupVersion);

            // 先嘗試從本機 Steam 安裝清單快速識別
            string localName = SteamGameLookup.TryGetLocalGameName(appId);
            if (!string.IsNullOrEmpty(localName))
            {
                labelGameNameValue.Text = localName;
                labelGameNameValue.ForeColor = Color.FromArgb(0, 90, 160);
            }
            else
            {
                labelGameNameValue.Text = "查詢遊戲名稱中...";
                labelGameNameValue.ForeColor = SystemColors.GrayText;
            }

            // 非同步查詢 Steam Store API（可取得繁體中文名稱或未安裝遊戲的名稱）
            ThreadPool.QueueUserWorkItem(_ =>
            {
                string onlineName = SteamGameLookup.TryGetOnlineGameName(appId);
                if (this.IsDisposed || !this.IsHandleCreated)
                {
                    return;
                }

                try
                {
                    this.BeginInvoke((MethodInvoker)delegate
                    {
                        if (this.IsDisposed || currentVersion != _lookupVersion)
                        {
                            return;
                        }

                        if (!string.IsNullOrEmpty(onlineName))
                        {
                            labelGameNameValue.Text = onlineName;
                            labelGameNameValue.ForeColor = Color.FromArgb(0, 90, 160);
                        }
                        else if (!string.IsNullOrEmpty(localName))
                        {
                            labelGameNameValue.Text = localName;
                            labelGameNameValue.ForeColor = Color.FromArgb(0, 90, 160);
                        }
                        else
                        {
                            labelGameNameValue.Text = "找不到對應遊戲名稱（請確認 AppID 或網路連線）";
                            labelGameNameValue.ForeColor = Color.DarkOrange;
                        }
                    });
                }
                catch { }
            });
        }

        private void ConnectSteamWithAppId(string appIdText, bool showErrorDialog)
        {
            uint appId;
            if (!uint.TryParse(appIdText, out appId) || appId == 0)
            {
                UpdateSteamUiState(false, "steam_appid 格式不正確");
                return;
            }

            // 停止舊的回呼並關閉既有 Steam 連線
            steamCallbackTimer.Stop();
            if (_steamInitialized)
            {
                try
                {
                    SteamAPI.Shutdown();
                }
                catch { }
                _steamInitialized = false;
            }

            // 寫入 steam_appid.txt 並同步更新環境變數
            try
            {
                string appIdFile = Path.Combine(Application.StartupPath, "steam_appid.txt");
                File.WriteAllText(appIdFile, appId.ToString(), new UTF8Encoding(false));
                Environment.SetEnvironmentVariable("SteamAppId", appId.ToString());
                Environment.SetEnvironmentVariable("SteamGameId", appId.ToString());
            }
            catch (Exception ex)
            {
                UpdateSteamUiState(false, "寫入 steam_appid.txt 失敗");
                if (showErrorDialog)
                {
                    MessageBox.Show("無法寫入 steam_appid.txt：\n" + ex.Message, "錯誤", MessageBoxButtons.OK, MessageBoxIcon.Error);
                }
                return;
            }

            try
            {
                if (SteamAPI.Init())
                {
                    _steamInitialized = true;
                    SteamWorkshopManager.Instance.ResetCallResults();
                    steamCallbackTimer.Start();

                    string persona = string.Empty;
                    try
                    {
                        persona = SteamFriends.GetPersonaName();
                    }
                    catch { }

                    string statusText = string.IsNullOrEmpty(persona)
                        ? string.Format("已連線 (AppID: {0})", SteamUtils.GetAppID())
                        : string.Format("已連線：{0} (AppID: {1})", persona, SteamUtils.GetAppID());

                    UpdateSteamUiState(true, statusText);
                }
                else
                {
                    UpdateSteamUiState(false, "無法初始化 Steam（請先登入 Steam 並確認帳號擁有此遊戲）");
                    if (showErrorDialog)
                    {
                        MessageBox.Show("無法初始化 Steam，請先登入 Steam 並確認 steam_appid 正確。", "通知", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                    }
                }
            }
            catch (DllNotFoundException ex)
            {
                UpdateSteamUiState(false, "找不到 steam_api.dll");
                if (showErrorDialog)
                {
                    MessageBox.Show("找不到 steam_api.dll：\n" + ex.Message, "錯誤", MessageBoxButtons.OK, MessageBoxIcon.Error);
                }
            }
            catch (Exception ex)
            {
                UpdateSteamUiState(false, "Steam 連線發生錯誤");
                if (showErrorDialog)
                {
                    MessageBox.Show("初始化 Steam 時發生錯誤：\n" + ex.Message, "錯誤", MessageBoxButtons.OK, MessageBoxIcon.Error);
                }
            }
        }

        private void UpdateSteamUiState(bool connected, string statusMessage)
        {
            _steamInitialized = connected;
            labelSteamStatusValue.Text = statusMessage;
            labelSteamStatusValue.ForeColor = connected ? Color.ForestGreen : Color.Firebrick;
            buttonNew.Enabled = connected;
            buttonEdit.Enabled = connected && (listBoxMod.SelectedIndex >= 0);
        }

        private void ListBoxMod_SelectedIndexChanged(object sender, EventArgs e)
        {
            buttonEdit.Enabled = _steamInitialized && (listBoxMod.SelectedIndex >= 0);
        }

        private void ButtonNew_Click(object sender, EventArgs e)
        {
            if (!_steamInitialized)
            {
                MessageBox.Show("請先輸入 steam_appid 並成功連線至 Steam。", "通知", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }

            using (var detailsForm = new ModDetailsForm(null))
            {
                if (detailsForm.ShowDialog(this) == DialogResult.OK)
                {
                    LoadLocalModFiles();
                }
            }
        }

        private void ButtonEdit_Click(object sender, EventArgs e)
        {
            if (!_steamInitialized)
            {
                MessageBox.Show("請先輸入 steam_appid 並成功連線至 Steam。", "通知", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }

            if (listBoxMod.SelectedIndex < 0 || listBoxMod.SelectedIndex >= _modItems.Count)
            {
                return;
            }

            SteamWorkshopItem selected = _modItems[listBoxMod.SelectedIndex];
            using (var detailsForm = new ModDetailsForm(selected))
            {
                if (detailsForm.ShowDialog(this) == DialogResult.OK)
                {
                    LoadLocalModFiles();
                }
            }
        }

        /// <summary>
        /// 取得並確保 mod 資料夾存在
        /// </summary>
        public static string GetModDirectory()
        {
            string modDir = Path.Combine(Application.StartupPath, "mod");
            if (!Directory.Exists(modDir))
            {
                Directory.CreateDirectory(modDir);
            }
            return modDir;
        }

        /// <summary>
        /// 讀取 mod 資料夾下所有 .mod 檔（絕不自動刪除任何檔案）
        /// </summary>
        public void LoadLocalModFiles()
        {
            _modItems.Clear();
            listBoxMod.Items.Clear();
            buttonEdit.Enabled = false;

            string dir;
            try
            {
                dir = GetModDirectory();
            }
            catch (Exception ex)
            {
                MessageBox.Show("建立或存取 mod 資料夾失敗：\n" + ex.Message, "錯誤", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return;
            }
            string[] modFiles;
            try
            {
                modFiles = Directory.GetFiles(dir, "*.mod", SearchOption.TopDirectoryOnly);
            }
            catch (Exception ex)
            {
                MessageBox.Show("讀取本機 .mod 檔案失敗：\n" + ex.Message, "錯誤", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return;
            }

            foreach (string file in modFiles)
            {
                try
                {
                    SteamWorkshopItem item = ReadModFile(file);
                    if (item != null && item.FileId != PublishedFileId_t.Invalid)
                    {
                        _modItems.Add(item);
                        listBoxMod.Items.Add(string.Format("{0} ({1})", item.Title, item.FileId));
                    }
                }
                catch (Exception ex)
                {
                    MessageBox.Show(string.Format("解析檔案 {0} 失敗：\n{1}", Path.GetFileName(file), ex.Message), "錯誤", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                }
            }
        }

        public static SteamWorkshopItem ReadModFile(string filePath)
        {
            var item = new SteamWorkshopItem();
            string[] lines = File.ReadAllLines(filePath, Encoding.UTF8);

            bool inDescription = false;
            var descBuilder = new StringBuilder();

            for (int i = 0; i < lines.Length; i++)
            {
                string line = lines[i];

                if (inDescription)
                {
                    if (line.Trim() == "}")
                    {
                        inDescription = false;
                        item.Description = descBuilder.ToString().TrimEnd('\r', '\n');
                    }
                    else
                    {
                        descBuilder.AppendLine(line);
                    }
                    continue;
                }

                if (line.StartsWith("ID:"))
                {
                    ulong idVal;
                    if (ulong.TryParse(line.Substring(3).Trim(), out idVal))
                    {
                        item.FileId = new PublishedFileId_t(idVal);
                    }
                }
                else if (line.StartsWith("Title:"))
                {
                    item.Title = line.Substring(6);
                }
                else if (line.StartsWith("Visibility:"))
                {
                    string vis = line.Substring(11).Trim();
                    if (vis.Equals("Public", StringComparison.OrdinalIgnoreCase))
                        item.Visibility = ERemoteStoragePublishedFileVisibility.k_ERemoteStoragePublishedFileVisibilityPublic;
                    else if (vis.Equals("FriendsOnly", StringComparison.OrdinalIgnoreCase))
                        item.Visibility = ERemoteStoragePublishedFileVisibility.k_ERemoteStoragePublishedFileVisibilityFriendsOnly;
                    else
                        item.Visibility = ERemoteStoragePublishedFileVisibility.k_ERemoteStoragePublishedFileVisibilityPrivate;
                }
                else if (line.StartsWith("ContentPath:"))
                {
                    item.UpdateContentPath = line.Substring(12).Trim();
                }
                else if (line.StartsWith("PreviewFilePath:"))
                {
                    item.UpdatePreviewPath = line.Substring(16).Trim();
                }
                else if (line.StartsWith("ChangeNotes:"))
                {
                    item.UpdateChangeNotes = line.Substring(12);
                }
                else if (line.StartsWith("Tags:"))
                {
                    string rawTags = line.Substring(5);
                    item.Tags = rawTags
                        .Split(new[] { ',', '，' }, StringSplitOptions.RemoveEmptyEntries)
                        .Select(t => t.Trim())
                        .Where(t => !string.IsNullOrEmpty(t))
                        .Distinct()
                        .ToList();
                }
                else if (line.StartsWith("Description:{"))
                {
                    inDescription = true;
                    descBuilder.Clear();
                }
            }

            return item;
        }

        public static void WriteModFile(SteamWorkshopItem item)
        {
            if (item == null || item.FileId == PublishedFileId_t.Invalid)
            {
                return;
            }

            string filePath = Path.Combine(GetModDirectory(), item.FileId.ToString() + ".mod");
            string visText = "Private";
            if (item.Visibility == ERemoteStoragePublishedFileVisibility.k_ERemoteStoragePublishedFileVisibilityPublic)
                visText = "Public";
            else if (item.Visibility == ERemoteStoragePublishedFileVisibility.k_ERemoteStoragePublishedFileVisibilityFriendsOnly)
                visText = "FriendsOnly";

            string tagsText = (item.Tags != null && item.Tags.Count > 0)
                ? string.Join(",", item.Tags)
                : string.Empty;

            var sb = new StringBuilder();
            sb.AppendLine("ID:" + item.FileId);
            sb.AppendLine("Title:" + (item.Title ?? string.Empty));
            sb.AppendLine("Visibility:" + visText);
            sb.AppendLine("ContentPath:" + (item.UpdateContentPath ?? string.Empty));
            sb.AppendLine("ChangeNotes:" + (item.UpdateChangeNotes ?? string.Empty));
            sb.AppendLine("PreviewFilePath:" + (item.UpdatePreviewPath ?? string.Empty));
            sb.AppendLine("Tags:" + tagsText);
            sb.AppendLine("Description:{");
            sb.AppendLine(item.Description ?? string.Empty);
            sb.AppendLine("}");

            File.WriteAllText(filePath, sb.ToString(), new UTF8Encoding(false));
        }
    }
}
