use std::net::SocketAddr;

#[tokio::main]
async fn main() {
    // 端口可由第一个参数指定；只绑定回环地址
    let port: u16 = std::env::args()
        .nth(1)
        .and_then(|p| p.parse().ok())
        .unwrap_or(8102);
    let addr = SocketAddr::from(([127, 0, 0, 1], port));
    let listener = tokio::net::TcpListener::bind(addr).await.expect("bind");
    println!("listening on http://{addr}");
    axum::serve(listener, items_api::app()).await.expect("serve");
}
