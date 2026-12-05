using System;
using System.Collections.Generic;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Windows.Forms;
using Steamworks;

namespace WorkshopUploader
{
    public class ModDetailsForm : Form
    {
        private readonly SteamWorkshopItem _editingItem;
        private readonly bool _isEditMode;

        private Label labelId;
        private TextBox textBoxId;
        private Label labelTitle;
        private TextBox textBoxTitle;
        private Label labelVis;
        private ComboBox comboBoxVis;
        private Label labelTags;
        private TextBox textBoxTags;
        private Label labelContent;
        private TextBox textBoxContent;
        private Button buttonBrowseContent;
        private Label labelDescription;
        private TextBox textBoxDescription;
        private Label labelChangeNote;
        private TextBox textBoxChangeNote;
        private PictureBox pictureBoxPreview;
        private Button buttonSelectPreview;
        private Button buttonOk;
        private Button buttonCancel;

        private string _selectedPreviewPath = string.Empty;
        private bool _isSubmitting = false;

        public ModDetailsForm(SteamWorkshopItem item)
        {
            _editingItem = item;
            _isEditMode = (item != null && item.FileId != PublishedFileId_t.Invalid);

            InitializeComponent();
            PopulateFields();

            SteamWorkshopManager.Instance.ItemCreated += OnItemCreated;
            SteamWorkshopManager.Instance.ItemUpdated += OnItemUpdated;
        }

        private void InitializeComponent()
        {
            this.Text = _isEditMode ? "編輯工作坊物品" : "創建工作坊物品";
            this.ClientSize = new Size(640, 515);
            this.FormBorderStyle = FormBorderStyle.FixedDialog;
            this.MaximizeBox = false;
            this.MinimizeBox = false;
            this.StartPosition = FormStartPosition.CenterParent;
            this.Font = new Font("Microsoft JhengHei UI", 9F, FontStyle.Regular);

            // 左側預覽圖區塊
            pictureBoxPreview = new PictureBox
            {
                Location = new Point(16, 16),
                Size = new Size(200, 200),
                BorderStyle = BorderStyle.FixedSingle,
                SizeMode = PictureBoxSizeMode.Zoom
            };

            buttonSelectPreview = new Button
            {
                Text = "選擇預覽圖",
                Location = new Point(16, 224),
                Size = new Size(200, 32),
                UseVisualStyleBackColor = true
            };
            buttonSelectPreview.Click += ButtonSelectPreview_Click;

            // 右側表單欄位
            int lx = 234;
            int tx = 315;
            int tw = 305;

            labelId = new Label { Text = "Steam ID：", Location = new Point(lx, 20), AutoSize = true };
            textBoxId = new TextBox { Location = new Point(tx, 17), Size = new Size(tw, 24), ReadOnly = true };

            labelTitle = new Label { Text = "標題：", Location = new Point(lx, 54), AutoSize = true };
            textBoxTitle = new TextBox { Location = new Point(tx, 51), Size = new Size(tw, 24) };

            labelVis = new Label { Text = "可見度：", Location = new Point(lx, 88), AutoSize = true };
            comboBoxVis = new ComboBox
            {
                Location = new Point(tx, 85),
                Size = new Size(tw, 24),
                DropDownStyle = ComboBoxStyle.DropDownList
            };
            comboBoxVis.Items.AddRange(new object[] { "僅限自己", "限朋友", "公開" });
            comboBoxVis.SelectedIndex = 0;

            labelTags = new Label { Text = "標籤：", Location = new Point(lx, 122), AutoSize = true };
            textBoxTags = new TextBox { Location = new Point(tx, 119), Size = new Size(tw, 24) };

            var labelTagsHint = new Label
            {
                Text = "多個標籤請用逗號分隔，例如：角色, 劇情, 介面",
                Location = new Point(tx, 146),
                AutoSize = true,
                ForeColor = SystemColors.GrayText,
                Font = new Font("Microsoft JhengHei UI", 8F, FontStyle.Regular)
            };

            labelContent = new Label { Text = "內容路徑：", Location = new Point(lx, 176), AutoSize = true };
            textBoxContent = new TextBox { Location = new Point(tx, 173), Size = new Size(tw - 42, 24) };
            buttonBrowseContent = new Button
            {
                Text = "...",
                Location = new Point(tx + tw - 36, 172),
                Size = new Size(36, 26),
                UseVisualStyleBackColor = true
            };
            buttonBrowseContent.Click += ButtonBrowseContent_Click;

            labelChangeNote = new Label { Text = "更新紀錄：", Location = new Point(lx, 212), AutoSize = true };
            textBoxChangeNote = new TextBox { Location = new Point(tx, 209), Size = new Size(tw, 24) };

            // 下方說明欄
            labelDescription = new Label { Text = "說明：", Location = new Point(16, 270), AutoSize = true };
            textBoxDescription = new TextBox
            {
                Location = new Point(16, 294),
                Size = new Size(604, 158),
                Multiline = true,
                ScrollBars = ScrollBars.Vertical
            };

            // 底部按鈕
            buttonOk = new Button
            {
                Text = _isEditMode ? "更新" : "創建",
                Location = new Point(368, 466),
                Size = new Size(120, 34),
                UseVisualStyleBackColor = true
            };
            buttonOk.Click += ButtonOk_Click;

            buttonCancel = new Button
            {
                Text = "取消",
                Location = new Point(500, 466),
                Size = new Size(120, 34),
                UseVisualStyleBackColor = true
            };
            buttonCancel.Click += (s, e) => this.Close();

            this.Controls.AddRange(new Control[]
            {
                pictureBoxPreview, buttonSelectPreview,
                labelId, textBoxId,
                labelTitle, textBoxTitle,
                labelVis, comboBoxVis,
                labelTags, textBoxTags, labelTagsHint,
                labelContent, textBoxContent, buttonBrowseContent,
                labelChangeNote, textBoxChangeNote,
                labelDescription, textBoxDescription,
                buttonOk, buttonCancel
            });

            this.FormClosing += ModDetailsForm_FormClosing;
        }

        private void PopulateFields()
        {
            if (!_isEditMode)
            {
                textBoxId.Text = "（建立後自動產生）";
                return;
            }

            textBoxId.Text = _editingItem.FileId.ToString();
            textBoxTitle.Text = _editingItem.Title ?? string.Empty;
            textBoxDescription.Text = _editingItem.Description ?? string.Empty;
            textBoxContent.Text = _editingItem.UpdateContentPath ?? string.Empty;
            textBoxChangeNote.Text = _editingItem.UpdateChangeNotes ?? string.Empty;

            if (_editingItem.Tags != null && _editingItem.Tags.Count > 0)
            {
                textBoxTags.Text = string.Join(", ", _editingItem.Tags);
            }

            switch (_editingItem.Visibility)
            {
                case ERemoteStoragePublishedFileVisibility.k_ERemoteStoragePublishedFileVisibilityPublic:
                    comboBoxVis.SelectedIndex = 2;
                    break;
                case ERemoteStoragePublishedFileVisibility.k_ERemoteStoragePublishedFileVisibilityFriendsOnly:
                    comboBoxVis.SelectedIndex = 1;
                    break;
                default:
                    comboBoxVis.SelectedIndex = 0;
                    break;
            }

            if (!string.IsNullOrEmpty(_editingItem.UpdatePreviewPath) && File.Exists(_editingItem.UpdatePreviewPath))
            {
                LoadPreviewImage(_editingItem.UpdatePreviewPath);
            }
        }

        private void ButtonSelectPreview_Click(object sender, EventArgs e)
        {
            using (var ofd = new OpenFileDialog())
            {
                ofd.Title = "請選取一個影像檔";
                ofd.Filter = "影像檔 (*.jpg;*.jpeg;*.png)|*.jpg;*.jpeg;*.png";
                if (ofd.ShowDialog(this) == DialogResult.OK)
                {
                    LoadPreviewImage(ofd.FileName);
                }
            }
        }

        private void LoadPreviewImage(string path)
        {
            try
            {
                byte[] bytes = File.ReadAllBytes(path);
                using (var ms = new MemoryStream(bytes))
                using (var img = Image.FromStream(ms))
                {
                    if (pictureBoxPreview.Image != null)
                    {
                        pictureBoxPreview.Image.Dispose();
                    }
                    pictureBoxPreview.Image = new Bitmap(img);
                }
                _selectedPreviewPath = path;
            }
            catch (Exception ex)
            {
                MessageBox.Show("無法讀取影像檔：\n" + ex.Message, "錯誤", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        private void ButtonBrowseContent_Click(object sender, EventArgs e)
        {
            using (var fbd = new FolderBrowserDialog())
            {
                fbd.Description = "請選擇存放內容的資料夾：";
                if (Directory.Exists(textBoxContent.Text))
                {
                    fbd.SelectedPath = textBoxContent.Text;
                }

                if (fbd.ShowDialog(this) == DialogResult.OK)
                {
                    textBoxContent.Text = fbd.SelectedPath;
                }
            }
        }

        private void ButtonOk_Click(object sender, EventArgs e)
        {
            if (_isSubmitting) return;

            string title = textBoxTitle.Text.Trim();
            string contentPath = textBoxContent.Text.Trim();

            if (string.IsNullOrEmpty(title))
            {
                MessageBox.Show("請輸入標題。", "通知", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }

            if (string.IsNullOrEmpty(contentPath) || !Directory.Exists(contentPath))
            {
                MessageBox.Show("請選擇有效的內容資料夾。", "通知", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }

            if (!Directory.EnumerateFileSystemEntries(contentPath).Any())
            {
                MessageBox.Show("資料夾不應該是空的。", "通知", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }

            if (!_isEditMode && string.IsNullOrEmpty(_selectedPreviewPath))
            {
                MessageBox.Show("請選取一個影像檔作為預覽圖。", "通知", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }

            var item = _isEditMode ? _editingItem : new SteamWorkshopItem();
            item.Title = title;
            item.Description = textBoxDescription.Text;
            item.UpdateContentPath = contentPath;
            item.UpdatePreviewPath = _selectedPreviewPath;
            item.UpdateChangeNotes = textBoxChangeNote.Text.Trim();
            item.Tags = ParseTags(textBoxTags.Text);

            switch (comboBoxVis.SelectedIndex)
            {
                case 2:
                    item.Visibility = ERemoteStoragePublishedFileVisibility.k_ERemoteStoragePublishedFileVisibilityPublic;
                    break;
                case 1:
                    item.Visibility = ERemoteStoragePublishedFileVisibility.k_ERemoteStoragePublishedFileVisibilityFriendsOnly;
                    break;
                default:
                    item.Visibility = ERemoteStoragePublishedFileVisibility.k_ERemoteStoragePublishedFileVisibilityPrivate;
                    break;
            }

            SetBusyState(true);

            try
            {
                if (_isEditMode)
                {
                    SteamWorkshopManager.Instance.UpdateItem(item);
                }
                else
                {
                    SteamWorkshopManager.Instance.CreateFromWorkshopItem(item);
                }
            }
            catch (Exception ex)
            {
                SetBusyState(false);
                MessageBox.Show("上傳失敗：\n" + ex.Message, "錯誤", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        private static List<string> ParseTags(string input)
        {
            if (string.IsNullOrWhiteSpace(input))
            {
                return new List<string>();
            }

            return input
                .Split(new[] { ',', '，' }, StringSplitOptions.RemoveEmptyEntries)
                .Select(t => t.Trim())
                .Where(t => !string.IsNullOrEmpty(t))
                .Distinct()
                .ToList();
        }

        private void OnItemCreated(object sender, ItemCreatedEventArgs e)
        {
            if (this.IsDisposed) return;

            if (e.Result != EResult.k_EResultOK || e.Item == null)
            {
                SetBusyState(false);
                MessageBox.Show("建立工作坊物品失敗，結果代碼：" + e.Result, "錯誤", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return;
            }

            textBoxId.Text = e.Item.FileId.ToString();
            try
            {
                SteamWorkshopManager.Instance.UpdateItem(e.Item);
            }
            catch (Exception ex)
            {
                SetBusyState(false);
                MessageBox.Show("上傳內容失敗：\n" + ex.Message, "錯誤", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        private void OnItemUpdated(object sender, ItemUpdatedEventArgs e)
        {
            if (this.IsDisposed) return;

            SetBusyState(false);

            if (e.Result == EResult.k_EResultOK && e.Item != null)
            {
                WorkshopForm.WriteModFile(e.Item);
                string msg = "上傳成功。";
                if (e.NeedsToAcceptWorkshopAgreement)
                {
                    msg += "\n\n提醒：請至 Steam 頁面同意《Steam 創意工坊法律協議》，物品才會對其他玩家公開顯示。";
                }
                MessageBox.Show(msg, "通知", MessageBoxButtons.OK, MessageBoxIcon.Information);
                this.DialogResult = DialogResult.OK;
                this.Close();
            }
            else
            {
                MessageBox.Show("上傳失敗，結果代碼：" + e.Result, "錯誤", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        private void SetBusyState(bool busy)
        {
            _isSubmitting = busy;
            this.UseWaitCursor = busy;
            buttonOk.Enabled = !busy;
            buttonCancel.Enabled = !busy;
            buttonSelectPreview.Enabled = !busy;
            buttonBrowseContent.Enabled = !busy;
        }

        private void ModDetailsForm_FormClosing(object sender, FormClosingEventArgs e)
        {
            if (_isSubmitting)
            {
                e.Cancel = true;
                return;
            }

            SteamWorkshopManager.Instance.ItemCreated -= OnItemCreated;
            SteamWorkshopManager.Instance.ItemUpdated -= OnItemUpdated;

            if (pictureBoxPreview.Image != null)
            {
                pictureBoxPreview.Image.Dispose();
                pictureBoxPreview.Image = null;
            }
        }
    }
}
