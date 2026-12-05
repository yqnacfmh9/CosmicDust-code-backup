using System;
using System.Windows.Forms;
using Steamworks;

namespace WorkshopUploader
{
    internal static class Program
    {
        [STAThread]
        private static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);

            if (!Packsize.Test())
            {
                MessageBox.Show("Steamworks.NET 組件平台版本不符（請確認以 x86 32位元編譯）。", "錯誤", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return;
            }

            if (!DllCheck.Test())
            {
                MessageBox.Show("steam_api.dll 平台版本不符或檔案損毀。", "錯誤", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return;
            }

            Application.Run(new WorkshopForm());
        }
    }
}
