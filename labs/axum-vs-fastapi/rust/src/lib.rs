//! axum 版本：与 python/app.py 遵守同一份接口契约。

use std::{
    collections::BTreeMap,
    sync::{Arc, Mutex},
};

use axum::{
    body::Bytes,
    extract::{Path, Query, State},
    http::StatusCode,
    response::{IntoResponse, Response},
    routing::get,
    Json, Router,
};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};

const CPU_MAX: u64 = 1_000_000;

#[derive(Clone, Serialize)]
struct Item {
    id: u64,
    name: String,
    price: i64,
}

#[derive(Deserialize)]
struct ItemIn {
    name: String,
    price: i64,
}

#[derive(Default)]
struct Db {
    next_id: u64,
    items: BTreeMap<u64, Item>,
}

type Shared = Arc<Mutex<Db>>;

fn err(status: StatusCode, msg: &str) -> Response {
    (status, Json(json!({ "error": msg }))).into_response()
}

fn parse_id(raw: &str) -> Option<u64> {
    if !raw.is_empty() && raw.bytes().all(|b| b.is_ascii_digit()) {
        raw.parse().ok()
    } else {
        None
    }
}

/// 手动解析请求体，以便把所有校验失败统一成契约里的 400。
fn parse_body(body: &Bytes) -> Option<ItemIn> {
    let v: ItemIn = serde_json::from_slice(body).ok()?;
    (!v.name.is_empty() && v.price >= 0).then_some(v)
}

async fn health() -> Json<Value> {
    Json(json!({ "status": "ok" }))
}

async fn create_item(State(db): State<Shared>, body: Bytes) -> Response {
    let Some(inp) = parse_body(&body) else {
        return err(StatusCode::BAD_REQUEST, "invalid");
    };
    let mut db = db.lock().unwrap();
    db.next_id += 1;
    let item = Item { id: db.next_id, name: inp.name, price: inp.price };
    db.items.insert(item.id, item.clone());
    (StatusCode::CREATED, Json(item)).into_response()
}

async fn list_items(State(db): State<Shared>) -> Json<Vec<Item>> {
    Json(db.lock().unwrap().items.values().cloned().collect())
}

async fn get_item(State(db): State<Shared>, Path(raw): Path<String>) -> Response {
    let found = parse_id(&raw).and_then(|i| db.lock().unwrap().items.get(&i).cloned());
    match found {
        Some(it) => Json(it).into_response(),
        None => err(StatusCode::NOT_FOUND, "not found"),
    }
}

async fn put_item(State(db): State<Shared>, Path(raw): Path<String>, body: Bytes) -> Response {
    // 与 FastAPI 一致：先校验请求体（400），再查 id（404）
    let Some(inp) = parse_body(&body) else {
        return err(StatusCode::BAD_REQUEST, "invalid");
    };
    let mut db = db.lock().unwrap();
    match parse_id(&raw).and_then(|i| db.items.get_mut(&i)) {
        Some(it) => {
            it.name = inp.name;
            it.price = inp.price;
            Json(it.clone()).into_response()
        }
        None => err(StatusCode::NOT_FOUND, "not found"),
    }
}

async fn delete_item(State(db): State<Shared>, Path(raw): Path<String>) -> Response {
    let removed = parse_id(&raw).and_then(|i| db.lock().unwrap().items.remove(&i));
    match removed {
        Some(_) => StatusCode::NO_CONTENT.into_response(),
        None => err(StatusCode::NOT_FOUND, "not found"),
    }
}

/// 试除法数 [2, n) 内的素数个数：与 Python 版同一算法。
pub fn count_primes(n: u64) -> u64 {
    (2..n)
        .filter(|&k| {
            let mut d = 2;
            while d * d <= k {
                if k % d == 0 {
                    return false;
                }
                d += 1;
            }
            true
        })
        .count() as u64
}

async fn cpu(Query(q): Query<BTreeMap<String, String>>) -> Response {
    let n = q.get("n").and_then(|s| parse_id(s)).filter(|n| (1..=CPU_MAX).contains(n));
    let Some(n) = n else {
        return err(StatusCode::BAD_REQUEST, "invalid");
    };
    // CPU 密集任务放到阻塞线程池，避免占住 async worker
    let primes = tokio::task::spawn_blocking(move || count_primes(n)).await.unwrap();
    Json(json!({ "n": n, "primes": primes })).into_response()
}

pub fn app() -> Router {
    let db: Shared = Arc::new(Mutex::new(Db::default()));
    Router::new()
        .route("/health", get(health))
        .route("/items", get(list_items).post(create_item))
        .route("/items/{id}", get(get_item).put(put_item).delete(delete_item))
        .route("/cpu", get(cpu))
        .with_state(db)
}
