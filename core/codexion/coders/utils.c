/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   utils.c                                            :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: sabo-gla <sabo-gla@student.42.fr>          #+#  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026-07-01 00:28:05 by sabo-gla          #+#    #+#             */
/*   Updated: 2026-07-01 00:28:05 by sabo-gla         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/time.h>

long long	current_time_ms(void)
{
	struct timeval	tv;

	gettimeofday(&tv, NULL);
	return ((long long)tv.tv_sec * 1000 + tv.tv_usec / 1000);
}

void	output_state(t_env *env, long long timestamp, int dev_id,
			const char *msg)
{
	pthread_mutex_lock(&env->lock_print);
	if (env->mute_logs)
	{
		pthread_mutex_unlock(&env->lock_print);
		return ;
	}
	if (strcmp(msg, "burned out") == 0)
		env->mute_logs = 1;
	printf("%lld %d %s\n", timestamp - env->config.init_time,
		dev_id, msg);
	pthread_mutex_unlock(&env->lock_print);
}

static int	is_valid_int(char *s)
{
	long long	val;
	int			i;

	if (*s == '\0')
		return (0);
	val = 0;
	i = 0;
	while (s[i] != '\0')
	{
		if (s[i] < '0' || s[i] > '9')
			return (0);
		val = val * 10 + (s[i] - '0');
		if (val > 2147483647)
			return (0);
		i++;
	}
	return (1);
}

static void	assign_vals(t_config *conf, char **av)
{
	conf->devs_count = atoi(av[1]);
	conf->burn_limit = atoi(av[2]);
	conf->run_duration = atoi(av[3]);
	conf->debug_duration = atoi(av[4]);
	conf->refactor_duration = atoi(av[5]);
	conf->compiles_target = atoi(av[6]);
	conf->cooldown_limit = atoi(av[7]);
}

int	parse_inputs(int ac, char **av, t_config *conf)
{
	int	i;

	if (ac != 9)
		return (0);
	i = 1;
	while (i <= 7)
	{
		if (!is_valid_int(av[i]))
			return (0);
		i++;
	}
	assign_vals(conf, av);
	if (strcmp(av[8], "fifo") == 0)
		conf->sched_mode = SCHEDULER_FIFO;
	else if (strcmp(av[8], "edf") == 0)
		conf->sched_mode = SCHEDULER_EDF;
	else
		return (0);
	return (conf->devs_count >= 1);
}
