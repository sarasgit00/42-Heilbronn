/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   codexion.h                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: sabo-gla <sabo-gla@student.42.fr>          #+#  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026-07-01 00:27:13 by sabo-gla          #+#    #+#             */
/*   Updated: 2026-07-01 00:27:13 by sabo-gla         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#ifndef CODEXION_H
# define CODEXION_H

# include "line.h"
# include <pthread.h>

# define STATE_INIT 0
# define STATE_WAITING 1
# define STATE_COMPILING 2
# define STATE_DEBUGGING 3
# define STATE_REFACTORING 4

struct	s_dev;
struct	s_usb;

typedef struct s_config
{
	int			devs_count;
	int			burn_limit;
	int			run_duration;
	int			debug_duration;
	int			refactor_duration;
	int			compiles_target;
	int			cooldown_limit;
	int			sched_mode;
	long long	init_time;
}	t_config;

typedef struct s_env
{
	t_config		config;
	int				sim_ended;
	int				mute_logs;
	pthread_mutex_t	lock_state;
	pthread_mutex_t	lock_print;
	pthread_cond_t	cond_monitor;
	struct s_dev	*dev_list;
	struct s_usb	*usb_list;
}	t_env;

typedef struct s_dev
{
	int				index;
	pthread_t		th;
	long long		expiry;
	long long		compile_start;
	int				count;
	int				status;
	t_env			*env;
	struct s_usb	*usb_l;
	struct s_usb	*usb_r;
}	t_dev;

typedef struct s_usb
{
	int				index;
	pthread_mutex_t	lock;
	pthread_cond_t	cond;
	int				owner_index;
	long long		cooldown_until;
	t_line			wait_line;
}	t_usb;

long long	current_time_ms(void);
void		output_state(t_env *env, long long timestamp, int dev_id,
				const char *msg);
int			parse_inputs(int ac, char **av, t_config *conf);
int			setup_environment(t_env *env);

int			grab_usb(t_usb *d, int dev_id, t_env *env);
void		free_usb(t_usb *d, t_env *env);
int			run_debugging(t_dev *self);
int			run_refactoring(t_dev *self);
void		*dev_run(void *arg);
void		*monitor_run(void *arg);

#endif