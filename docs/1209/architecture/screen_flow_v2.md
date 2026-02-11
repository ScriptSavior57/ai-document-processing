# 画面遷移図 v2

```mermaid
flowchart LR
    Login[ログイン画面] --> DocSelect[文書選択画面]

    DocSelect -->|募集文書| Recruit
    DocSelect -->|融資契約書| Loan
    DocSelect -->|地域貢献応募用紙| Community

    %% 3. 地域貢献応募用紙フロー
    subgraph 地域貢献応募用紙フロー
        Community[地域貢献応募用紙<br>点検履歴/新規選択画面]
        C_Upload[ファイルアップロード]
        C_Complete[完了画面]
        Community -->|新規作成| C_Upload
        Community -->|履歴選択| C_Complete
        C_Upload --> C_Complete
    end
    %% 2. 融資契約書フロー
    subgraph 融資契約書フロー
        Loan[融資契約書<br>点検履歴/新規選択画面]
        L_Upload[ファイルアップロード]
        L_Inspect[目検画面]
        L_PDF[PDF書き込み画面]
        L_Complete[完了画面]
        Loan -->|新規点検| L_Upload
        Loan -->|履歴選択| L_Inspect
        L_Upload --> L_Inspect
        L_Inspect <--> L_PDF
        L_Inspect -->|完了| L_Complete
    end
    %% 1. 募集文書フロー
    subgraph 募集文書フロー
        Recruit[募集文書<br>点検履歴/新規選択画面]
        R_Upload[ファイルアップロード]
        R_External[外部データ入力]
        R_Split[商品分割確認]
        R_Inspect[目検画面]
        R_PDF[PDF書き込み画面]
        R_Complete[完了画面]
        
        Recruit -->|新規点検| R_Upload
        Recruit -->|履歴選択| R_Inspect
        R_Upload --> R_External
        R_External --> R_Split
        R_Split --> R_Inspect
        R_Inspect <--> R_PDF
        R_Inspect -->|完了| R_Complete
    end



    style Login fill:#d4edda,stroke:#28a745
    style R_Complete fill:#f8d7da,stroke:#dc3545
    style L_Complete fill:#f8d7da,stroke:#dc3545
    style C_Complete fill:#f8d7da,stroke:#dc3545
