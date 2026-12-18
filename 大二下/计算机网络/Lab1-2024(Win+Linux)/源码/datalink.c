#include <stdio.h>
#include <string.h>

#include "protocol.h"
#include "datalink.h"


#define DATA_TIMER 2900
#define ACK_TIMER 1200
#define MAX_SEQ 45
#define NR_BUFS ((MAX_SEQ + 1) / 2)

//为了压缩NAK和ACK帧的长度，将ack和seq调换了位置，这样ACK帧和NAK帧的长度为2字节，但是日志中Send DATA和Recv DATA的输出仍然是seq在前，ack在后
struct FRAME {
	unsigned char kind; /* FRAME_DATA */
	unsigned char ack;
	unsigned char seq;
	unsigned char data[PKT_LEN];
	unsigned int padding;
};

static unsigned char ack_expected = 0;          //发送窗口左边界
static unsigned char next_frame_to_send = 0;    //下一个待发送的帧的序号
static unsigned char nbuffered = 0;             //当前已发送但未确认的帧数
static unsigned char frame_expected = 0;        //接收端当前想要的序号
static unsigned char too_far = NR_BUFS;         //接收窗口的右边界

static unsigned char out_buf[NR_BUFS][PKT_LEN];
static unsigned char in_buf[NR_BUFS][PKT_LEN];
static int arrived[NR_BUFS];

static int phl_ready = 0;
static int no_nak = 1;

static int between(unsigned char a, unsigned char b, unsigned char c)
{
	return (((a <= b) && (b < c)) || ((c < a) && (a <= b)) ||
		((c < a) && (b < c)));
}

static void inc(unsigned char *num)
{
	if (*num < MAX_SEQ)
		(*num)++;
	else
		*num = 0;
}

//累计确认
static void handle_ack(unsigned char ack_nr)
{
	while (between(ack_expected, ack_nr, next_frame_to_send)) {
		nbuffered--;
		stop_timer(ack_expected);
		inc(&ack_expected);
	}
}

static void put_frame(unsigned char *frame, int len)
{
	*(unsigned int *)(frame + len) = crc32(frame, len);
	send_frame(frame, len + 4);
	phl_ready = 0;
}

static void send_data_frame(unsigned char frame_nr)
{
	struct FRAME s;

	s.kind = FRAME_DATA;
	s.seq = frame_nr;
	s.ack = (frame_expected + MAX_SEQ) % (MAX_SEQ + 1);    //稍带确认

	memcpy(s.data, out_buf[frame_nr % NR_BUFS], PKT_LEN);

	dbg_frame("Send DATA %d %d, ID %d\n", s.seq, s.ack, *(short *)s.data);

	put_frame((unsigned char *)&s, 3 + PKT_LEN);
	start_timer(frame_nr, DATA_TIMER);
	stop_ack_timer();
}

//若无数据可捎带，就单独发ACK帧
static void send_ack_frame(void)
{
	struct FRAME s;

	s.kind = FRAME_ACK;
	s.ack = (frame_expected + MAX_SEQ) % (MAX_SEQ + 1);

	dbg_frame("Send ACK  %d\n", s.ack);

	put_frame((unsigned char *)&s, 2);
	stop_ack_timer();
}

//请重传第nak_nr帧
static void send_nak_frame(unsigned char nak_nr)
{
	struct FRAME s;

	s.kind = FRAME_NAK;
	s.ack = nak_nr;

	dbg_frame("Send NAK  %d\n", s.ack);

	put_frame((unsigned char *)&s, 2);
	no_nak = 0;
}

int main(int argc, char **argv)
{
	int event, arg;
	struct FRAME f;
	int len = 0;

	protocol_init(argc, argv);
	lprintf("Designed by Zheng Hongnv, build: " __DATE__ "  " __TIME__
		"\n");

	disable_network_layer();

	for (;;) {
		event = wait_for_event(&arg);

		switch (event) {
		case NETWORK_LAYER_READY:
			get_packet(out_buf[next_frame_to_send % NR_BUFS]);   //从网络层拿包放进发送缓存
			nbuffered++;
			send_data_frame(next_frame_to_send);
			inc(&next_frame_to_send);
			break;

		case PHYSICAL_LAYER_READY:
			phl_ready = 1;
			break;

		case FRAME_RECEIVED:
			len = recv_frame((unsigned char *)&f, sizeof f);
			//最短帧长为2 + 4 = 6字节，且CRC校验必须通过，否则丢弃该帧
			if (len < 6 || crc32((unsigned char *)&f, len) != 0) {
				dbg_event(
					"**** Receiver Error, Bad CRC Checksum\n");
				if (no_nak)
					send_nak_frame(frame_expected);
				break;
			}

			if (f.kind == FRAME_DATA && len != 3 + PKT_LEN + 4) {
				dbg_event(
					"**** Receiver Error, Bad DATA Length\n");
				if (no_nak)
					send_nak_frame(frame_expected);
				break;
			}

			if ((f.kind == FRAME_ACK || f.kind == FRAME_NAK) &&
			    len != 2 + 4) {
				dbg_event(
					"**** Receiver Error, Bad CTRL Length\n");
				break;
			}

			if (f.kind != FRAME_DATA && f.kind != FRAME_ACK &&
			    f.kind != FRAME_NAK) {
				dbg_event("**** Receiver Error, Bad KIND\n");
				break;
			}

			//把已经被对方确认的发送帧从窗口里滑出去
			if (f.kind == FRAME_ACK) {
				dbg_frame("Recv ACK  %d\n", f.ack);
				if (f.ack <= MAX_SEQ)
					handle_ack(f.ack);
			}

			//收到NAK帧，重传NAK帧里ack字段指定的帧
			if (f.kind == FRAME_NAK) {
				dbg_frame("Recv NAK  %d\n", f.ack);
				if (f.ack <= MAX_SEQ &&
				    between(ack_expected, f.ack,
					    next_frame_to_send))
					send_data_frame(f.ack);
			}


			if (f.kind == FRAME_DATA) {
				dbg_frame("Recv DATA %d %d, ID %d\n", f.seq,
					  f.ack, *(short *)f.data);

				if (f.seq > MAX_SEQ) {
					dbg_event(
						"**** Receiver Error, Bad SEQ Number\n");
					break;
				}

				if (f.ack <= MAX_SEQ)
					handle_ack(f.ack);


				if (between(frame_expected, f.seq, too_far)) {
					if (!arrived[f.seq % NR_BUFS]) {
						arrived[f.seq % NR_BUFS] = 1;
						memcpy(in_buf[f.seq % NR_BUFS],
						       f.data, PKT_LEN);
					}

					if (f.seq != frame_expected && no_nak)
						send_nak_frame(frame_expected);

					//连续把已经收到的帧从窗口里滑出去，并把它们交付给网络层
					while (arrived[frame_expected %
						       NR_BUFS]) {
						put_packet(
							in_buf[frame_expected %
							       NR_BUFS],
							PKT_LEN);
						arrived[frame_expected %
							NR_BUFS] = 0;
						no_nak = 1;
						inc(&frame_expected);
						inc(&too_far);
						start_ack_timer(ACK_TIMER);
					}
				}
			}
			break;

		case DATA_TIMEOUT: {
			dbg_event("---- DATA %d timeout\n", arg);
			if (between(ack_expected, arg, next_frame_to_send))
				send_data_frame((unsigned char)arg);
			break;
		}

		case ACK_TIMEOUT: {
			dbg_event("---- ACK timeout\n");
			send_ack_frame();
			break;
		}
		}
		if (nbuffered < NR_BUFS && phl_ready)
			enable_network_layer();
		else
			disable_network_layer();
	}
}
