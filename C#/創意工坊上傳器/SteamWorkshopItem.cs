using System.Collections.Generic;
using Steamworks;

namespace WorkshopUploader
{
    public class SteamWorkshopItem
    {
        public PublishedFileId_t FileId { get; set; }
        public string Title { get; set; }
        public string Description { get; set; }
        public ERemoteStoragePublishedFileVisibility Visibility { get; set; }
        public string UpdateContentPath { get; set; }
        public string UpdatePreviewPath { get; set; }
        public string UpdateChangeNotes { get; set; }
        public List<string> Tags { get; set; }

        public SteamWorkshopItem()
        {
            FileId = PublishedFileId_t.Invalid;
            Title = string.Empty;
            Description = string.Empty;
            Visibility = ERemoteStoragePublishedFileVisibility.k_ERemoteStoragePublishedFileVisibilityPrivate;
            UpdateContentPath = string.Empty;
            UpdatePreviewPath = string.Empty;
            UpdateChangeNotes = string.Empty;
            Tags = new List<string>();
        }

        public override string ToString()
        {
            return string.IsNullOrEmpty(Title) ? FileId.ToString() : Title;
        }
    }
}
