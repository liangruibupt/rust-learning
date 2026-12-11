use std::process::ExitCode;

fn main() -> ExitCode {
    match logstat::run(std::env::args_os()) {
        Ok(()) => ExitCode::SUCCESS,
        Err(e) => {
            // 与 Python 版一致：错误信息写到 stderr，退出码 2
            eprintln!("error: {e}");
            ExitCode::from(2)
        }
    }
}
