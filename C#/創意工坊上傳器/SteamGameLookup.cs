using System;
using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Text;
using System.Text.RegularExpressions;
using Microsoft.Win32;

namespace WorkshopUploader
{
    public static class SteamGameLookup
    {
        /// <summary>
        /// 嘗試從本機 Steam 安裝目錄的 appmanifest 讀取遊戲名稱（離線可用、速度快）
        /// </summary>
        public static string TryGetLocalGameName(uint appId)
        {
            try
            {
                string steamPath = GetSteamInstallPath();
                if (string.IsNullOrEmpty(steamPath))
                {
                    return null;
                }

                List<string> libraries = GetSteamLibraryFolders(steamPath);
                string manifestName = "appmanifest_" + appId + ".acf";

                foreach (string lib in libraries)
                {
                    string acfPath = Path.Combine(Path.Combine(lib, "steamapps"), manifestName);
                    if (File.Exists(acfPath))
                    {
                        string content = File.ReadAllText(acfPath, Encoding.UTF8);
                        Match match = Regex.Match(content, "\"name\"\\s+\"([^\"]+)\"", RegexOptions.IgnoreCase);
                        if (match.Success)
                        {
                            return match.Groups[1].Value;
                        }
                    }
                }
            }
            catch
            {
                // 忽略本機讀取錯誤，交由線上 API 備援
            }

            return null;
        }

        /// <summary>
        /// 透過 Steam Store API 線上查詢遊戲名稱（優先取得繁體中文名稱）
        /// </summary>
        public static string TryGetOnlineGameName(uint appId)
        {
            try
            {
                // 啟用 TLS 1.2 (3072) 以確保在 .NET Framework 4.x 下可正常連線 HTTPS
                ServicePointManager.SecurityProtocol = (SecurityProtocolType)3072 | SecurityProtocolType.Tls;

                string url = "https://store.steampowered.com/api/appdetails?appids=" + appId + "&l=tchinese";
                using (var client = new WebClient())
                {
                    client.Encoding = Encoding.UTF8;
                    client.Headers[HttpRequestHeader.UserAgent] = "WorkshopUploader/1.0";
                    string json = client.DownloadString(url);
                    return ParseGameNameFromStoreJson(json);
                }
            }
            catch
            {
                return null;
            }
        }

        private static string ParseGameNameFromStoreJson(string json)
        {
            if (string.IsNullOrEmpty(json))
            {
                return null;
            }

            // 確認該 AppID 查詢成功
            if (json.IndexOf("\"success\":true", StringComparison.OrdinalIgnoreCase) < 0)
            {
                return null;
            }

            // 定位到 "data":{ 區塊，避免誤抓其他欄位
            int dataIdx = json.IndexOf("\"data\":{", StringComparison.OrdinalIgnoreCase);
            if (dataIdx < 0)
            {
                return null;
            }

            string dataSegment = json.Substring(dataIdx);
            Match nameMatch = Regex.Match(dataSegment, "\"name\"\\s*:\\s*\"((?:\\\\.|[^\"\\\\])*)\"");
            if (!nameMatch.Success)
            {
                return null;
            }

            return UnescapeJsonString(nameMatch.Groups[1].Value);
        }

        private static string UnescapeJsonString(string raw)
        {
            if (string.IsNullOrEmpty(raw))
            {
                return raw;
            }

            string unescaped = Regex.Replace(raw, @"\\u([0-9a-fA-F]{4})", m =>
            {
                int code = Convert.ToInt32(m.Groups[1].Value, 16);
                return char.ConvertFromUtf32(code);
            });

            unescaped = unescaped
                .Replace("\\\"", "\"")
                .Replace("\\\\", "\\")
                .Replace("\\/", "/")
                .Replace("\\n", "\n")
                .Replace("\\r", "\r")
                .Replace("\\t", "\t");

            return unescaped;
        }

        private static string GetSteamInstallPath()
        {
            string[] regPaths =
            {
                @"Software\Valve\Steam",
                @"SOFTWARE\WOW6432Node\Valve\Steam",
                @"SOFTWARE\Valve\Steam"
            };

            try
            {
                using (RegistryKey key = Registry.CurrentUser.OpenSubKey(regPaths[0]))
                {
                    if (key != null)
                    {
                        object val = key.GetValue("SteamPath") ?? key.GetValue("InstallPath");
                        if (val != null && Directory.Exists(val.ToString()))
                        {
                            return val.ToString();
                        }
                    }
                }
            }
            catch { }

            for (int i = 1; i < regPaths.Length; i++)
            {
                try
                {
                    using (RegistryKey key = Registry.LocalMachine.OpenSubKey(regPaths[i]))
                    {
                        if (key != null)
                        {
                            object val = key.GetValue("InstallPath");
                            if (val != null && Directory.Exists(val.ToString()))
                            {
                                return val.ToString();
                            }
                        }
                    }
                }
                catch { }
            }

            return null;
        }

        private static List<string> GetSteamLibraryFolders(string steamPath)
        {
            var folders = new List<string>();
            if (!string.IsNullOrEmpty(steamPath))
            {
                folders.Add(steamPath.Replace('/', '\\'));
            }

            string vdfPath = Path.Combine(Path.Combine(steamPath, "steamapps"), "libraryfolders.vdf");
            if (!File.Exists(vdfPath))
            {
                return folders;
            }

            try
            {
                string content = File.ReadAllText(vdfPath, Encoding.UTF8);
                MatchCollection matches = Regex.Matches(content, "\"path\"\\s+\"([^\"]+)\"", RegexOptions.IgnoreCase);
                foreach (Match m in matches)
                {
                    string path = m.Groups[1].Value.Replace("\\\\", "\\").Replace('/', '\\');
                    if (Directory.Exists(path) && !folders.Contains(path))
                    {
                        folders.Add(path);
                    }
                }
            }
            catch { }

            return folders;
        }
    }
}
