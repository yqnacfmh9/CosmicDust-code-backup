using System;
using Steamworks;

namespace WorkshopUploader
{
    public class ItemCreatedEventArgs : EventArgs
    {
        public SteamWorkshopItem Item { get; set; }
        public EResult Result { get; set; }
        public bool NeedsToAcceptWorkshopAgreement { get; set; }
    }

    public class ItemUpdatedEventArgs : EventArgs
    {
        public SteamWorkshopItem Item { get; set; }
        public EResult Result { get; set; }
        public bool NeedsToAcceptWorkshopAgreement { get; set; }
    }

    public class SteamWorkshopManager
    {
        private static SteamWorkshopManager _instance;
        public static SteamWorkshopManager Instance
        {
            get
            {
                if (_instance == null)
                {
                    _instance = new SteamWorkshopManager();
                }
                return _instance;
            }
        }

        private CallResult<CreateItemResult_t> _createItemCallResult;
        private CallResult<SubmitItemUpdateResult_t> _submitItemUpdateCallResult;
        private SteamWorkshopItem _pendingItem;

        public event EventHandler<ItemCreatedEventArgs> ItemCreated;
        public event EventHandler<ItemUpdatedEventArgs> ItemUpdated;

        private SteamWorkshopManager()
        {
            ResetCallResults();
        }

        /// <summary>
        /// 切換 AppID 重新初始化 SteamAPI 後，重建 CallResult 綁定
        /// </summary>
        public void ResetCallResults()
        {
            if (_createItemCallResult != null)
            {
                _createItemCallResult.Dispose();
            }
            if (_submitItemUpdateCallResult != null)
            {
                _submitItemUpdateCallResult.Dispose();
            }

            _createItemCallResult = CallResult<CreateItemResult_t>.Create(OnItemCreated);
            _submitItemUpdateCallResult = CallResult<SubmitItemUpdateResult_t>.Create(OnItemUpdated);
        }

        public void CreateFromWorkshopItem(SteamWorkshopItem item)
        {
            if (item == null)
            {
                throw new ArgumentNullException("item");
            }

            _pendingItem = item;
            SteamAPICall_t handle = SteamUGC.CreateItem(
                SteamUtils.GetAppID(),
                EWorkshopFileType.k_EWorkshopFileTypeCommunity
            );
            _createItemCallResult.Set(handle);
        }

        private void OnItemCreated(CreateItemResult_t callback, bool ioFailure)
        {
            SteamWorkshopItem item = _pendingItem;
            if (item != null && !ioFailure && callback.m_eResult == EResult.k_EResultOK)
            {
                item.FileId = callback.m_nPublishedFileId;
            }

            EventHandler<ItemCreatedEventArgs> handler = ItemCreated;
            if (handler != null)
            {
                handler(this, new ItemCreatedEventArgs
                {
                    Item = item,
                    Result = ioFailure ? EResult.k_EResultIOFailure : callback.m_eResult,
                    NeedsToAcceptWorkshopAgreement = callback.m_bUserNeedsToAcceptWorkshopLegalAgreement
                });
            }
        }

        public void UpdateItem(SteamWorkshopItem item)
        {
            if (item == null)
            {
                throw new ArgumentNullException("item");
            }

            if (item.FileId == PublishedFileId_t.Invalid)
            {
                throw new ArgumentException("工作坊物品沒有有效的 Steam ID。");
            }

            _pendingItem = item;

            UGCUpdateHandle_t updateHandle = SteamUGC.StartItemUpdate(SteamUtils.GetAppID(), item.FileId);
            if (updateHandle == UGCUpdateHandle_t.Invalid)
            {
                throw new InvalidOperationException("無法取得工作坊更新控制代碼。");
            }

            if (!string.IsNullOrEmpty(item.Title))
            {
                SteamUGC.SetItemTitle(updateHandle, item.Title);
            }

            if (item.Description != null)
            {
                SteamUGC.SetItemDescription(updateHandle, item.Description);
            }

            SteamUGC.SetItemVisibility(updateHandle, item.Visibility);

            if (!string.IsNullOrEmpty(item.UpdateContentPath))
            {
                SteamUGC.SetItemContent(updateHandle, item.UpdateContentPath);
            }

            if (!string.IsNullOrEmpty(item.UpdatePreviewPath))
            {
                SteamUGC.SetItemPreview(updateHandle, item.UpdatePreviewPath);
            }

            if (item.Tags != null)
            {
                SteamUGC.SetItemTags(updateHandle, item.Tags);
            }

            SteamAPICall_t submitHandle = SteamUGC.SubmitItemUpdate(updateHandle, item.UpdateChangeNotes ?? string.Empty);
            _submitItemUpdateCallResult.Set(submitHandle);
        }

        private void OnItemUpdated(SubmitItemUpdateResult_t callback, bool ioFailure)
        {
            SteamWorkshopItem item = _pendingItem;
            EventHandler<ItemUpdatedEventArgs> handler = ItemUpdated;
            if (handler != null)
            {
                handler(this, new ItemUpdatedEventArgs
                {
                    Item = item,
                    Result = ioFailure ? EResult.k_EResultIOFailure : callback.m_eResult,
                    NeedsToAcceptWorkshopAgreement = callback.m_bUserNeedsToAcceptWorkshopLegalAgreement
                });
            }
        }
    }
}
