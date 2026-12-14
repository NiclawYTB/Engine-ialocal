use serde::Serialize;
use serde_json::Value;
use std::net::Ipv4Addr;
use std::process::Command;
use tauri::async_runtime;
use url::{Host, Url};

#[derive(Debug, Serialize)]
#[serde(rename_all = "camelCase")]
struct RuntimeStatus {
    connected: bool,
    server_url: String,
    details: Value,
}

fn validate_loopback_url(value: &str) -> Result<String, String> {
    let parsed = Url::parse(value.trim())
        .map_err(|_| "Adresse invalide. Exemple : http://127.0.0.1:8188".to_string())?;

    let local = match parsed.host() {
        Some(Host::Domain(host)) => host.eq_ignore_ascii_case("localhost"),
        Some(Host::Ipv4(address)) => address == Ipv4Addr::LOCALHOST,
        Some(Host::Ipv6(address)) => address.is_loopback(),
        None => false,
    };

    if !matches!(parsed.scheme(), "http" | "https")
        || !local
        || !parsed.username().is_empty()
        || parsed.password().is_some()
        || parsed.path() != "/"
        || parsed.query().is_some()
        || parsed.fragment().is_some()
    {
        return Err(
            "Seule une adresse HTTP(S) loopback sans identifiants ni chemin est autorisée."
                .to_string(),
        );
    }

    Ok(parsed.origin().ascii_serialization())
}

#[tauri::command]
async fn check_runtime(server_url: String) -> Result<RuntimeStatus, String> {
    let safe = validate_loopback_url(&server_url)?;
    async_runtime::spawn_blocking(move || {
        let output = Command::new("localai-engine")
            .args(["--server", safe.as_str(), "--request-timeout", "5", "status"])
            .output()
            .map_err(|error| {
                format!(
                    "Le CLI localai-engine est introuvable. Installe le runtime Python et ajoute son dossier Scripts au PATH. ({error})"
                )
            })?;

        if !output.status.success() {
            let detail = String::from_utf8_lossy(&output.stderr);
            return Err(if detail.trim().is_empty() {
                format!("Le runtime a quitté avec le code {}.", output.status)
            } else {
                detail.trim().to_string()
            });
        }

        let details: Value = serde_json::from_slice(&output.stdout)
            .map_err(|_| "Le runtime a renvoyé un JSON invalide.".to_string())?;

        Ok(RuntimeStatus {
            connected: true,
            server_url: safe,
            details,
        })
    })
    .await
    .map_err(|error| format!("Échec de la commande locale : {error}"))?
}

#[cfg(test)]
mod tests {
    use super::validate_loopback_url;

    #[test]
    fn accepts_local_addresses() {
        assert_eq!(
            validate_loopback_url("http://127.0.0.1:8188").unwrap(),
            "http://127.0.0.1:8188"
        );
        assert_eq!(
            validate_loopback_url("http://localhost:8188").unwrap(),
            "http://localhost:8188"
        );
        assert_eq!(
            validate_loopback_url("http://[::1]:8188").unwrap(),
            "http://[::1]:8188"
        );
    }

    #[test]
    fn rejects_remote_and_non_http() {
        assert!(validate_loopback_url("http://192.168.1.5:8188").is_err());
        assert!(validate_loopback_url("https://example.com").is_err());
        assert!(validate_loopback_url("ftp://localhost").is_err());
    }

    #[test]
    fn rejects_non_loopback_ipv4_and_lookalike_hosts() {
        assert!(validate_loopback_url("http://127.0.0.2:8188").is_err());
        assert!(validate_loopback_url("http://localhost.example:8188").is_err());
        assert!(validate_loopback_url("http://notlocalhost:8188").is_err());
    }

    #[test]
    fn rejects_credentials_paths_queries_and_fragments() {
        for value in [
            "http://user:pass@localhost:8188",
            "http://localhost:8188/api",
            "http://localhost:8188?token=x",
            "http://localhost:8188#fragment",
        ] {
            assert!(validate_loopback_url(value).is_err());
        }
    }
}

fn main() {
    tauri::Builder::default()
        .invoke_handler(tauri::generate_handler![check_runtime])
        .run(tauri::generate_context!())
        .expect("error while running LocalAI Engine");
}
