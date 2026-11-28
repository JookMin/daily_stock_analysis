# 설정 페이지 초안 보호 / Unsaved settings protection

## 한국어

설정 페이지는 일반 설정, 모델 채널 및 스케줄 스위치의 저장되지 않은 초안(일시적으로 유효하지 않은 채널 이름 포함)을 통합적으로 추적합니다. 설정 카테고리를 전환해도 이러한 로컬 편집 내용은 유지됩니다.

- 새로고침, 탭 닫기, 사이트 내 링크 이동 또는 브라우저 앞으로/뒤로 가기로 페이지를 떠날 때 저장되지 않은 초안이 있으면 확인 창이 표시됩니다
- 떠나기를 취소하면 초안이 유지되며, 폐기를 확인하면 모든 초안을 정리한 뒤 원래 목적지로 이동합니다
- 초기화는 일반 설정, 모델 채널 및 스케줄 로컬 오버라이드를 동시에 복원하며, 모델 채널은 여전히 별도의 저장 버튼으로 제출합니다
- 모델 저장 및 그 이후의 새로고침이 진행 중일 때는 초기화, 가져오기, 사이트 내 떠나기 확인이 완료될 때까지 대기합니다. 이미 전송된 저장 요청은 페이지를 떠나도 취소되지 않습니다
- 환경 백업을 가져오기 전에도 숨겨진 카테고리의 초안을 확인하며, 가져오기 확인을 취소하면 편집 내용이 유지됩니다
- 설정 페이지에서 로그아웃할 때는 저장되지 않은 설정을 폐기할지 먼저 명시적으로 확인합니다. 취소하면 세션과 초안이 유지되고, 확인하면 로그아웃합니다. 이미 전송된 저장 요청은 로그아웃으로 취소되지 않으며, 세션 만료 후 다시 로그인할 때도 원래 사이트 내 목적지의 query/hash가 유지됩니다
- 서버가 가져오기를 수락하면 이후 새로고침이 실패하거나 모델 채널 설정이 변경되지 않았더라도 이전 초안을 모두 정리합니다. 가져오기에 실패하면 편집 내용이 유지됩니다. 가져오기 및 새로고침 중에는 편집, 저장, 초기화 및 떠나기 확인을 일시 중지하여 이전 초안이 가져온 결과를 덮어쓰지 않도록 합니다

네이티브 새로고침/닫기 확인 창의 문구와 표시 조건은 브라우저가 결정하며, 일반적으로 페이지에서 사용자 상호작용이 먼저 있어야 합니다. 브라우저를 강제 종료하는 등의 경우에는 확인 창 표시를 보장할 수 없습니다. 초안은 현재 페이지 메모리에만 유지되며, 자동 저장이나 새로고침 후 복원은 제공하지 않습니다.

## English

Settings tracks unsaved generic configuration, model-channel edits, and scheduler overrides, including temporarily invalid channel names. Switching categories retains these local drafts.

- Refresh, tab close, in-app links, and browser Back/Forward warn before discarding unsaved edits
- Cancel preserves drafts; confirmed discard clears all draft owners and continues to the original destination
- Reset restores generic fields, model channels, and local scheduler overrides; model channels retain their separate Save button
- While a model save or its subsequent refresh is pending, Reset, Import, and in-app departure confirmation wait for completion; leaving cannot cancel a request already sent
- Backup import also checks drafts hidden in other categories; cancelling its confirmation preserves those edits
- Logout from Settings explicitly confirms discarding unsaved edits before ending the session. Cancel preserves the session and drafts; confirmation logs out without cancelling requests already sent. Session-expiry login redirects preserve the original internal destination's query and fragment
- Once the server accepts an import, all previous drafts are discarded even if the subsequent refresh fails or model-channel configuration is unchanged; a rejected import preserves edits. Editing, saving, resetting, and confirmed departure wait for import and refresh to finish

Native unload wording and display conditions are controlled by the browser and generally require prior user interaction. A forced browser termination cannot guarantee a prompt. Drafts live only in the current page's memory; this feature does not autosave or restore them after a refresh.
