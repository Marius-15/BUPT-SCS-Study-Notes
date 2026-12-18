onerror {quit -f}
vlib work
vlog -work work P10417.vo
vlog -work work P10417.vt
vsim -novopt -c -t 1ps -L cycloneiv_ver -L altera_ver -L altera_mf_ver -L 220model_ver -L sgate work.P10417_vlg_vec_tst
vcd file -direction P10417.msim.vcd
vcd add -internal P10417_vlg_vec_tst/*
vcd add -internal P10417_vlg_vec_tst/i1/*
add wave /*
run -all
